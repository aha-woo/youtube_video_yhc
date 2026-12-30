from __future__ import annotations

import argparse
import re
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg

from models import TimelineFile

ROOT = Path(__file__).resolve().parent.parent


def _build_bgm_bed(timeline: TimelineFile, out_wav: Path, ffmpeg_exe: str) -> None:
    tracks = timeline.audio.bgm_tracks
    total_s = timeline.meta.total_duration_ms / 1000.0
    if not tracks:
        subprocess.run(
            [
                ffmpeg_exe, "-y",
                "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={total_s:.3f}",
                str(out_wav),
            ],
            check=True,
            capture_output=True,
        )
        return

    xfade_s = 1.5
    inputs: list[str] = []
    filter_parts: list[str] = []

    for i, tr in enumerate(tracks):
        src_path = ROOT / tr.file
        inputs.extend(["-stream_loop", "-1", "-i", str(src_path)])
        seg_dur = max(0.5, (tr.end_ms - tr.start_ms) / 1000.0)
        # Pad internal tracks slightly so crossfade preserves exact total timeline length
        trim_dur = seg_dur + (xfade_s if i < len(tracks) - 1 else 0.0)
        filter_parts.append(
            f"[{i}:a]atrim=0:{trim_dur:.3f},asetpts=PTS-STARTPTS,"
            f"aresample=48000,aformat=channel_layouts=stereo[b{i}]"
        )

    if len(tracks) == 1:
        filter_parts.append(f"[b0]afade=t=in:st=0:d=0.6,afade=t=out:st={max(0, total_s-1.2):.3f}:d=1.2[bgm_out]")
    else:
        prev = "b0"
        for i in range(1, len(tracks)):
            nxt = f"b{i}"
            out_label = "bgm_pre" if i == len(tracks) - 1 else f"bm{i}"
            filter_parts.append(f"[{prev}][{nxt}]acrossfade=d={xfade_s:.2f}:c1=tri:c2=tri[{out_label}]")
            prev = out_label
        filter_parts.append(
            f"[bgm_pre]atrim=0:{total_s:.3f},afade=t=in:st=0:d=0.6,"
            f"afade=t=out:st={max(0, total_s-1.4):.3f}:d=1.4[bgm_out]"
        )

    cmd = [
        ffmpeg_exe, "-y",
        *inputs,
        "-filter_complex", ";".join(filter_parts),
        "-map", "[bgm_out]",
        "-ar", "48000", "-ac", "2",
        str(out_wav),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg BGM bed build failed:\n{res.stderr}")


def _measure_loudness(media_path: Path, ffmpeg_exe: str) -> str:
    res = subprocess.run(
        [
            ffmpeg_exe, "-i", str(media_path),
            "-af", "ebur128=framelog=verbose",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    match_i = re.findall(r"I:\s*([-\d.]+)\s*LUFS", res.stderr)
    match_tp = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", res.stderr)
    lufs = match_i[-1] if match_i else "unknown"
    peak = match_tp[-1] if match_tp else "unknown"
    return f"I={lufs} LUFS, TruePeak~{peak} dBFS"


def mix_project_audio(project_id: str) -> Path:
    project_dir = ROOT / "projects" / project_id
    output_dir = ROOT / "outputs" / project_id
    output_dir.mkdir(parents=True, exist_ok=True)

    timeline = TimelineFile.model_validate_json((project_dir / "timeline.json").read_text(encoding="utf-8"))
    raw_video = output_dir / "raw_video.mp4"
    voice_wav = project_dir / "voice.wav"
    final_video = output_dir / "final_video.mp4"
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    if not raw_video.exists():
        raise FileNotFoundError(f"Missing raw_video.mp4 at {raw_video}")
    if not voice_wav.exists():
        raise FileNotFoundError(f"Missing voice.wav at {voice_wav}")

    with tempfile.TemporaryDirectory() as tmpdir:
        bgm_bed = Path(tmpdir) / "bgm_bed.wav"
        _build_bgm_bed(timeline, bgm_bed, ffmpeg_exe)

        # Input 0: raw_video.mp4 (video + voice + SFX from Remotion)
        # Input 1: bgm_bed.wav (mood-switched seamless BGM)
        # Input 2: voice.wav (clean sidechain trigger for ducking)
        # Ducking: BGM sits gently around -15dB in pauses and ducks down ~-24dB during speech
        filter_complex = (
            "[0:a]aresample=48000,aformat=channel_layouts=stereo[v_sfx];"
            "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22[bgm_lvl];"
            "[2:a]aresample=48000,aformat=channel_layouts=stereo[sc_voice];"
            "[bgm_lvl][sc_voice]sidechaincompress="
            "threshold=0.025:ratio=6:attack=40:release=350:makeup=1[bgm_ducked];"
            "[v_sfx][bgm_ducked]amix=inputs=2:duration=first:normalize=0,"
            "loudnorm=I=-14:TP=-1.0:LRA=11[a_final]"
        )

        cmd = [
            ffmpeg_exe, "-y",
            "-i", str(raw_video),
            "-i", str(bgm_bed),
            "-i", str(voice_wav),
            "-filter_complex", filter_complex,
            "-map", "0:v:0",
            "-map", "[a_final]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "48000",
            "-movflags", "+faststart",
            str(final_video),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
        if res.returncode != 0:
            raise RuntimeError(f"FFmpeg final mix failed:\n{res.stderr}")

    loudness = _measure_loudness(final_video, ffmpeg_exe)
    size_mb = final_video.stat().st_size / (1024 * 1024)
    print(f"Final video mixed: {final_video} ({size_mb:.2f} MB) | {loudness}")
    return final_video


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply BGM crossfade, sidechain ducking, and -14 LUFS loudnorm.")
    parser.add_argument("--project", required=True, help="Project ID under projects/")
    args = parser.parse_args()
    mix_project_audio(args.project)


if __name__ == "__main__":
    main()
