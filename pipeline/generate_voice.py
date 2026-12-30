from __future__ import annotations

import argparse
import asyncio
import json
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np

from models import BeatTiming, ScriptFile, WordTiming, WordsFile

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_RATE = 48000
FALLBACK_VOICE = "en-US-GuyNeural"


def _decode_mp3_to_pcm(mp3_path: Path, ffmpeg_exe: str) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = Path(tmp.name)
    try:
        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-i",
                str(mp3_path),
                "-ac",
                "1",
                "-ar",
                str(SAMPLE_RATE),
                "-sample_fmt",
                "s16",
                str(wav_path),
            ],
            check=True,
            capture_output=True,
        )
        with wave.open(str(wav_path), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
        return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    finally:
        wav_path.unlink(missing_ok=True)


def _trim_silence(samples: np.ndarray, threshold: float = 0.008, pad_ms: int = 25) -> tuple[np.ndarray, int]:
    if samples.size == 0:
        return samples, 0
    active = np.flatnonzero(np.abs(samples) > threshold)
    if active.size == 0:
        return samples, 0
    pad = int(SAMPLE_RATE * pad_ms / 1000.0)
    start = max(0, int(active[0]) - pad)
    end = min(len(samples), int(active[-1]) + pad + 1)
    trim_start_ms = int(round(start / SAMPLE_RATE * 1000.0))
    return samples[start:end], trim_start_ms


def _proportional_words(text: str, duration_ms: int, beat_id: str, offset_ms: int) -> list[WordTiming]:
    tokens = [t for t in re.findall(r"\S+", text) if t]
    if not tokens:
        return []
    weights = [max(1, len(re.sub(r"[^\w]", "", t))) for t in tokens]
    total_w = sum(weights)
    cursor = float(offset_ms)
    out: list[WordTiming] = []
    for tok, w in zip(tokens, weights):
        span = duration_ms * (w / total_w)
        out.append(
            WordTiming(
                text=tok,
                start_ms=int(round(cursor)),
                end_ms=int(round(cursor + span)),
                beat_id=beat_id,
            )
        )
        cursor += span
    return out


def _align_punctuation(raw_words: list[dict], narration: str) -> list[dict]:
    """Attach trailing punctuation from narration onto WordBoundary tokens for cleaner subtitles."""
    tokens = re.findall(r"\S+", narration)
    if not tokens or not raw_words:
        return raw_words
    out: list[dict] = []
    ti = 0
    for item in raw_words:
        wtext = item["text"]
        wnorm = re.sub(r"[^\w]", "", wtext).lower()
        chosen = wtext
        # Look ahead slightly in case Edge-TTS splits hyphenated or numeric phrases
        for k in range(ti, min(len(tokens), ti + 3)):
            tnorm = re.sub(r"[^\w]", "", tokens[k]).lower()
            if wnorm and (wnorm == tnorm or (len(wnorm) >= 2 and tnorm.startswith(wnorm))):
                chosen = tokens[k] if wnorm == tnorm else wtext
                ti = k + 1
                break
        out.append({**item, "text": chosen})
    return out


async def _synth_beat(text: str, voice: str, rate: str, mp3_path: Path) -> list[dict]:
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    boundaries: list[dict] = []
    with mp3_path.open("wb") as f:
        async for chunk in comm.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                f.write(chunk["data"])
            elif ctype == "WordBoundary":
                offset_ms = int(round(chunk["offset"] / 10_000.0))
                dur_ms = int(round(chunk["duration"] / 10_000.0))
                boundaries.append(
                    {
                        "text": chunk["text"],
                        "start_ms": offset_ms,
                        "end_ms": offset_ms + max(dur_ms, 20),
                    }
                )
    return boundaries


async def _generate_project_voice(project_dir: Path, voice_override: str | None, rate: str) -> None:
    script = ScriptFile.model_validate_json((project_dir / "script.json").read_text(encoding="utf-8"))
    voice = voice_override or script.voice
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    segments: list[np.ndarray] = []
    all_words: list[WordTiming] = []
    beat_timings: list[BeatTiming] = []
    cursor_ms = 0
    real_boundary_count = 0

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_root = Path(tmpdir)
        for beat in script.beats:
            if beat.kind == "chapter_card":
                dur_ms = beat.duration_ms or 1800
                beat_start_ms = cursor_ms
                silence_samples = int(round(SAMPLE_RATE * dur_ms / 1000.0))
                segments.append(np.zeros(silence_samples, dtype=np.float32))
                beat_end_ms = beat_start_ms + dur_ms
                beat_timings.append(
                    BeatTiming(
                        beat_id=beat.id,
                        kind="chapter_card",
                        text=beat.chapter_title or beat.narration,
                        mood=beat.mood,
                        start_ms=beat_start_ms,
                        end_ms=beat_end_ms,
                        speech_end_ms=beat_end_ms,
                        word_boundary_source="chapter_card_silence",
                    )
                )
                cursor_ms = beat_end_ms
                continue

            mp3_path = tmp_root / f"{beat.id}.mp3"
            used_voice = voice
            try:
                boundaries = await _synth_beat(beat.narration, voice, rate, mp3_path)
            except Exception as exc:
                print(f"[warn] Voice {voice} failed on {beat.id} ({exc}); retrying with {FALLBACK_VOICE}")
                used_voice = FALLBACK_VOICE
                boundaries = await _synth_beat(beat.narration, FALLBACK_VOICE, rate, mp3_path)
            voice = used_voice

            pcm = _decode_mp3_to_pcm(mp3_path, ffmpeg_exe)
            trimmed, trim_start_ms = _trim_silence(pcm)
            speech_dur_ms = int(round(len(trimmed) / SAMPLE_RATE * 1000.0))
            beat_start_ms = cursor_ms
            speech_end_ms = beat_start_ms + speech_dur_ms

            if boundaries:
                aligned = _align_punctuation(boundaries, beat.narration)
                for b in aligned:
                    local_s = max(0, b["start_ms"] - trim_start_ms)
                    local_e = max(local_s + 20, min(speech_dur_ms, b["end_ms"] - trim_start_ms))
                    all_words.append(
                        WordTiming(
                            text=b["text"],
                            start_ms=beat_start_ms + local_s,
                            end_ms=beat_start_ms + local_e,
                            beat_id=beat.id,
                        )
                    )
                real_boundary_count += len(aligned)
                source = "edge_tts_word_boundary"
            else:
                print(f"[warn] No WordBoundary returned for {beat.id}; using proportional fallback.")
                all_words.extend(_proportional_words(beat.narration, speech_dur_ms, beat.id, beat_start_ms))
                source = "proportional_fallback"

            segments.append(trimmed)
            pause_samples = int(round(SAMPLE_RATE * beat.pause_after_ms / 1000.0))
            if pause_samples > 0:
                segments.append(np.zeros(pause_samples, dtype=np.float32))
            beat_end_ms = speech_end_ms + beat.pause_after_ms

            beat_timings.append(
                BeatTiming(
                    beat_id=beat.id,
                    kind="narration",
                    text=beat.narration,
                    mood=beat.mood,
                    start_ms=beat_start_ms,
                    end_ms=beat_end_ms,
                    speech_end_ms=speech_end_ms,
                    word_boundary_source=source,
                )
            )
            cursor_ms = beat_end_ms

    # Append gentle 250ms tail room so final word & reverb never clip
    tail_samples = int(round(SAMPLE_RATE * 0.25))
    segments.append(np.zeros(tail_samples, dtype=np.float32))
    full_audio = np.concatenate(segments)
    peak = float(np.max(np.abs(full_audio))) if full_audio.size else 0.0
    if peak > 1e-6:
        full_audio = full_audio * (0.90 / peak)

    voice_wav = project_dir / "voice.wav"
    pcm_i16 = np.clip(full_audio * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(voice_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm_i16.tobytes())

    total_duration_ms = int(round(len(pcm_i16) / SAMPLE_RATE * 1000.0))
    words_doc = WordsFile(
        video_id=script.video_id,
        voice=voice,
        sample_rate=SAMPLE_RATE,
        total_duration_ms=total_duration_ms,
        beats=beat_timings,
        words=all_words,
    )
    words_path = project_dir / "words.json"
    words_path.write_text(words_doc.model_dump_json(indent=2), encoding="utf-8")

    print(
        f"Voice generated: {voice_wav} | duration={total_duration_ms}ms "
        f"| beats={len(beat_timings)} | total_words={len(all_words)} "
        f"| real_word_boundaries={real_boundary_count} | voice={voice}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Edge-TTS voiceover + word-level timestamps.")
    parser.add_argument("--project", required=True, help="Project ID under projects/")
    parser.add_argument("--voice", default=None, help="Override TTS voice name.")
    parser.add_argument("--rate", default="+6%", help="Speech rate adjustment, e.g. +6%.")
    args = parser.parse_args()

    project_dir = ROOT / "projects" / args.project
    if not (project_dir / "script.json").exists():
        raise FileNotFoundError(f"Missing script.json in {project_dir}")

    asyncio.run(_generate_project_voice(project_dir, args.voice, args.rate))


if __name__ == "__main__":
    main()
