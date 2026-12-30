from __future__ import annotations

import argparse
import asyncio
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np

from models import BeatTiming, ScriptFile, WordTiming, WordsFile

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_RATE = 48000
FALLBACK_VOICE = "en-US-GuyNeural"
DEFAULT_ELEVENLABS_VOICE_ID = "nPczCjzI2devNBz1zQrb"  # Brian (American narrator)
DEFAULT_ELEVENLABS_MODEL_ID = "eleven_multilingual_v2"


def _load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _chars_to_word_boundaries(alignment: dict | None) -> list[dict]:
    """Convert ElevenLabs character-level alignment arrays into word-level start/end ms."""
    if not alignment:
        return []
    chars = alignment.get("characters") or []
    starts = alignment.get("character_start_times_seconds") or []
    ends = alignment.get("character_end_times_seconds") or []
    n = min(len(chars), len(starts), len(ends))
    if n == 0:
        return []

    words: list[dict] = []
    buf: list[str] = []
    w_start: float | None = None
    w_end: float = 0.0

    def flush() -> None:
        nonlocal buf, w_start, w_end
        if not buf or w_start is None:
            buf = []
            w_start = None
            return
        text = "".join(buf).strip()
        if text:
            s_ms = int(round(w_start * 1000.0))
            e_ms = max(s_ms + 20, int(round(w_end * 1000.0)))
            words.append({"text": text, "start_ms": s_ms, "end_ms": e_ms})
        buf = []
        w_start = None

    for i in range(n):
        ch = chars[i]
        if ch.isspace():
            flush()
            continue
        if w_start is None:
            w_start = float(starts[i])
        w_end = float(ends[i])
        buf.append(ch)
    flush()
    return words


def _synth_beat_elevenlabs(
    text: str,
    voice_id: str,
    model_id: str,
    api_key: str,
    mp3_path: Path,
    *,
    speed: float = 1.04,
    previous_text: str | None = None,
    next_text: str | None = None,
) -> list[dict]:
    url = (
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps"
        "?output_format=mp3_44100_128"
    )
    payload_obj: dict = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.78,
            "style": 0.22,
            "use_speaker_boost": True,
            "speed": max(0.7, min(1.2, speed)),
        },
    }
    if previous_text:
        payload_obj["previous_text"] = previous_text
    if next_text:
        payload_obj["next_text"] = next_text

    req = urllib.request.Request(
        url,
        data=json.dumps(payload_obj).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")[:400]
            last_err = RuntimeError(f"ElevenLabs API HTTP {exc.code}: {err_body}")
            if exc.code in (429, 500, 502, 503, 504) and attempt < 3:
                wait_s = 2.0 * attempt
                print(f"[warn] ElevenLabs transient HTTP {exc.code} (attempt {attempt}/3); retrying in {wait_s:.0f}s...")
                time.sleep(wait_s)
                continue
            raise last_err from exc
        except Exception as exc:
            last_err = exc
            if attempt < 3:
                wait_s = 2.0 * attempt
                print(f"[warn] ElevenLabs network error ({exc}) (attempt {attempt}/3); retrying in {wait_s:.0f}s...")
                time.sleep(wait_s)
                continue
            raise
    else:
        raise RuntimeError(f"ElevenLabs API failed after retries: {last_err}")

    audio_b64 = data.get("audio_base64")
    if not audio_b64:
        raise RuntimeError("ElevenLabs API response missing audio_base64.")
    mp3_path.write_bytes(base64.b64decode(audio_b64))

    alignment = data.get("alignment") or data.get("normalized_alignment")
    return _chars_to_word_boundaries(alignment)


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


async def _generate_project_voice(
    project_dir: Path,
    voice_override: str | None,
    rate: str,
    backend_override: str | None,
) -> None:
    _load_dotenv(ROOT / ".env")
    script = ScriptFile.model_validate_json((project_dir / "script.json").read_text(encoding="utf-8"))

    raw_backend = (backend_override or os.environ.get("TTS_BACKEND", "auto")).strip().lower()
    el_api_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if raw_backend == "auto":
        active_backend = "elevenlabs" if el_api_key else "edge_tts"
    elif raw_backend in ("elevenlabs", "edge_tts"):
        active_backend = raw_backend
    else:
        raise ValueError(f"Unsupported TTS_BACKEND '{raw_backend}'. Use auto | elevenlabs | edge_tts.")

    if active_backend == "elevenlabs":
        if not el_api_key:
            raise RuntimeError(
                "TTS_BACKEND=elevenlabs requires ELEVENLABS_API_KEY in .env (copy from .env.example)."
            )
        el_voice_id = (
            voice_override
            or os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
            or DEFAULT_ELEVENLABS_VOICE_ID
        )
        el_model_id = (
            os.environ.get("ELEVENLABS_MODEL_ID", "").strip()
            or DEFAULT_ELEVENLABS_MODEL_ID
        )
        try:
            el_speed = float(os.environ.get("ELEVENLABS_SPEED", "0.96"))
        except ValueError:
            el_speed = 0.96
        voice = f"elevenlabs:{el_voice_id}"
        print(f"Using ElevenLabs TTS | voice_id={el_voice_id} | model={el_model_id} | speed={el_speed}")
    else:
        el_voice_id = ""
        el_model_id = ""
        el_speed = 1.0
        voice = voice_override or script.voice
        print(f"Using Edge-TTS | voice={voice} | rate={rate}")

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    segments: list[np.ndarray] = []
    all_words: list[WordTiming] = []
    beat_timings: list[BeatTiming] = []
    cursor_ms = 0
    real_boundary_count = 0

    narration_indices = [i for i, b in enumerate(script.beats) if b.kind != "chapter_card"]
    cache_dir = project_dir / ".tts_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_hits = 0

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_root = Path(tmpdir)
        for idx, beat in enumerate(script.beats):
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
            if active_backend == "elevenlabs":
                cache_key_raw = f"elevenlabs|{el_voice_id}|{el_model_id}|{el_speed:.3f}|{beat.narration}"
                cache_hash = hashlib.sha256(cache_key_raw.encode("utf-8")).hexdigest()[:16]
                cached_mp3 = cache_dir / f"{beat.id}_{cache_hash}.mp3"
                cached_align = cache_dir / f"{beat.id}_{cache_hash}.json"
                if cached_mp3.exists() and cached_align.exists():
                    shutil.copy2(cached_mp3, mp3_path)
                    boundaries = json.loads(cached_align.read_text(encoding="utf-8"))
                    cache_hits += 1
                else:
                    pos_in_narr = narration_indices.index(idx)
                    prev_text = (
                        script.beats[narration_indices[pos_in_narr - 1]].narration
                        if pos_in_narr > 0
                        else None
                    )
                    next_text = (
                        script.beats[narration_indices[pos_in_narr + 1]].narration
                        if pos_in_narr + 1 < len(narration_indices)
                        else None
                    )
                    boundaries = await asyncio.to_thread(
                        _synth_beat_elevenlabs,
                        beat.narration,
                        el_voice_id,
                        el_model_id,
                        el_api_key,
                        mp3_path,
                        speed=el_speed,
                        previous_text=prev_text,
                        next_text=next_text,
                    )
                    shutil.copy2(mp3_path, cached_mp3)
                    cached_align.write_text(json.dumps(boundaries, ensure_ascii=False), encoding="utf-8")
                boundary_source_name = "elevenlabs_char_alignment"
            else:
                used_voice = voice
                cache_key_raw = f"edge_tts|{used_voice}|{rate}|{beat.narration}"
                cache_hash = hashlib.sha256(cache_key_raw.encode("utf-8")).hexdigest()[:16]
                cached_mp3 = cache_dir / f"edge_{beat.id}_{cache_hash}.mp3"
                cached_align = cache_dir / f"edge_{beat.id}_{cache_hash}.json"
                if cached_mp3.exists() and cached_align.exists():
                    shutil.copy2(cached_mp3, mp3_path)
                    boundaries = json.loads(cached_align.read_text(encoding="utf-8"))
                    cache_hits += 1
                else:
                    boundaries = []
                    last_exc: Exception | None = None
                    for attempt in range(1, 6):
                        try:
                            boundaries = await _synth_beat(beat.narration, used_voice, rate, mp3_path)
                            last_exc = None
                            break
                        except Exception as exc:
                            last_exc = exc
                            if attempt == 2 and used_voice != FALLBACK_VOICE:
                                print(f"[warn] Voice {used_voice} failed on {beat.id} ({exc}); switching to {FALLBACK_VOICE}")
                                used_voice = FALLBACK_VOICE
                            wait_s = min(10.0, 2.0 * attempt)
                            print(f"[warn] Edge-TTS failed on {beat.id} (attempt {attempt}/5: {exc}); retrying in {wait_s:.1f}s...")
                            await asyncio.sleep(wait_s)
                    if last_exc is not None:
                        raise RuntimeError(f"Edge-TTS failed on {beat.id} after 5 retries: {last_exc}") from last_exc
                    shutil.copy2(mp3_path, cached_mp3)
                    cached_align.write_text(json.dumps(boundaries, ensure_ascii=False), encoding="utf-8")
                    await asyncio.sleep(0.35)
                voice = used_voice
                boundary_source_name = "edge_tts_word_boundary"

            pcm = _decode_mp3_to_pcm(mp3_path, ffmpeg_exe)
            trimmed, trim_start_ms = _trim_silence(pcm)
            speech_dur_ms = int(round(len(trimmed) / SAMPLE_RATE * 1000.0))
            beat_start_ms = cursor_ms
            speech_end_ms = beat_start_ms + speech_dur_ms

            if boundaries:
                aligned = (
                    boundaries
                    if active_backend == "elevenlabs"
                    else _align_punctuation(boundaries, beat.narration)
                )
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
                source = boundary_source_name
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
        f"| real_word_boundaries={real_boundary_count} | cache_hits={cache_hits} | voice={voice}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate TTS voiceover + word-level timestamps (ElevenLabs or Edge-TTS).")
    parser.add_argument("--project", required=True, help="Project ID under projects/")
    parser.add_argument("--backend", choices=["auto", "elevenlabs", "edge_tts"], default=None, help="Override TTS_BACKEND from .env.")
    parser.add_argument("--voice", default=None, help="Override TTS voice name (Edge-TTS) or voice_id (ElevenLabs).")
    parser.add_argument("--rate", default="+0%", help="Edge-TTS speech rate adjustment, e.g. +0% or -4%.")
    args = parser.parse_args()

    project_dir = ROOT / "projects" / args.project
    if not (project_dir / "script.json").exists():
        raise FileNotFoundError(f"Missing script.json in {project_dir}")

    asyncio.run(_generate_project_voice(project_dir, args.voice, args.rate, args.backend))


if __name__ == "__main__":
    main()
