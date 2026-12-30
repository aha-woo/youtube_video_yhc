from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

from models import TimelineFile

ROOT = Path(__file__).resolve().parent.parent
REMOTION_DIR = ROOT / "remotion-studio"
PUBLIC_DIR = REMOTION_DIR / "public"


def _run(cmd: list[str], cwd: Path | None = None) -> None:
    resolved = list(cmd)
    if os.name == "nt" and resolved[0] == "npx":
        npx_path = shutil.which("npx.cmd") or shutil.which("npx")
        if npx_path:
            resolved[0] = npx_path
    print(f"> {' '.join(str(c) for c in resolved)}")
    res = subprocess.run(resolved, cwd=str(cwd or ROOT))
    if res.returncode != 0:
        raise RuntimeError(f"Command failed (exit {res.returncode}): {' '.join(resolved)}")


def _sync_public_assets(project_dir: Path) -> None:
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    dst_assets = PUBLIC_DIR / "assets"
    if dst_assets.exists():
        shutil.rmtree(dst_assets)
    shutil.copytree(ROOT / "assets", dst_assets)

    for fname in ("timeline.json", "words.json", "voice.wav"):
        src = project_dir / fname
        if not src.exists():
            raise FileNotFoundError(f"Missing required project file: {src}")
        shutil.copy2(src, PUBLIC_DIR / fname)
    print(f"Synced assets + project files to {PUBLIC_DIR}")


def _extract_preview_frames(video_path: Path, timeline: TimelineFile, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    for sc in timeline.scenes:
        if sc.layout == "chapter_card":
            sample_ms = (sc.start_ms + sc.end_ms) / 2.0
        else:
            sample_ms = min(sc.end_ms - 550, max(sc.start_ms + 500, sc.end_ms - 550))
        ts = sample_ms / 1000.0
        png_path = out_dir / f"{sc.id}.png"
        res = subprocess.run(
            [
                ffmpeg_exe, "-y",
                "-ss", f"{ts:.3f}",
                "-i", str(video_path),
                "-frames:v", "1",
                str(png_path),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
        )
        if res.returncode != 0:
            raise RuntimeError(f"Failed to extract frame for {sc.id}: {res.stderr}")
    print(f"Extracted {len(timeline.scenes)} scene preview frames to {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run full Stick-Figure Video-as-Code pipeline.")
    parser.add_argument("--project", required=True, help="Project ID under projects/")
    parser.add_argument("--skip-voice", action="store_true", help="Reuse existing voice.wav and words.json.")
    parser.add_argument("--skip-render", action="store_true", help="Skip Remotion render and only mix/extract.")
    parser.add_argument(
        "--tts-backend",
        choices=["auto", "elevenlabs", "edge_tts"],
        default=None,
        help="Override TTS_BACKEND for voice synthesis (use edge_tts for free draft runs).",
    )
    parser.add_argument(
        "--draft",
        action="store_true",
        help="Fast draft render at 0.5x scale (960x540) for rapid pacing/layout review.",
    )
    parser.add_argument(
        "--burn-subtitles",
        action="store_true",
        help="Burn hardcoded subtitles into video (default: off for YouTube widescreen; exports .srt instead).",
    )
    args = parser.parse_args()

    project_dir = ROOT / "projects" / args.project
    output_dir = ROOT / "outputs" / args.project
    frames_dir = output_dir / "preview_frames"
    output_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

    py = sys.executable

    # 1. Ensure persistent local libraries exist (idempotent)
    _run([py, str(ROOT / "pipeline" / "init_audio_library.py")])
    _run([py, str(ROOT / "pipeline" / "init_svg_library.py")])
    _run([py, str(ROOT / "pipeline" / "scan_assets.py")])

    # 2. Audio-First voice generation & WordBoundary alignment
    if not args.skip_voice or not (project_dir / "voice.wav").exists():
        voice_cmd = [py, str(ROOT / "pipeline" / "generate_voice.py"), "--project", args.project]
        if args.tts_backend:
            voice_cmd.extend(["--backend", args.tts_backend])
        _run(voice_cmd)

    # 3. Compile & validate timeline.json
    _run([py, str(ROOT / "pipeline" / "build_timeline.py"), "--project", args.project])
    timeline = TimelineFile.model_validate_json((project_dir / "timeline.json").read_text(encoding="utf-8"))

    # 4. Sync persistent assets + project files into remotion-studio/public
    _sync_public_assets(project_dir)

    # 5. Render video (without BGM so FFmpeg performs clean sidechain ducking) + thumbnail
    raw_video = output_dir / "raw_video.mp4"
    thumb_png = output_dir / "thumbnail.png"
    props_file = output_dir / "render_props.json"
    props_file.write_text(
        json.dumps({"includeBgmInRender": False, "showSubtitles": bool(args.burn_subtitles)}),
        encoding="utf-8",
    )

    if not args.skip_render:
        render_cmd = [
            "npx", "remotion", "render", "src/index.ts", "StickFigureVideo",
            str(raw_video),
            f"--props={props_file}",
            "--concurrency=4",
        ]
        if args.draft:
            render_cmd.append("--scale=0.5")
        _run(render_cmd, cwd=REMOTION_DIR)
        _run(
            [
                "npx", "remotion", "still", "src/index.ts", "Thumbnail",
                str(thumb_png),
            ],
            cwd=REMOTION_DIR,
        )

    # 6. Mix mood-switched BGM + sidechain ducking + YouTube -14 LUFS loudnorm
    _run([py, str(ROOT / "pipeline" / "mix_audio.py"), "--project", args.project])

    # 7. Export YouTube external .srt subtitles
    _run([py, str(ROOT / "pipeline" / "export_subtitles.py"), "--project", args.project])

    # 8. Extract inspection frames
    _extract_preview_frames(output_dir / "final_video.mp4", timeline, frames_dir)
    print(f"\nDONE! Output ready at: {output_dir / 'final_video.mp4'}")
    print(f"Thumbnail ready at:    {thumb_png}")
    print(f"Subtitles ready at:    {output_dir / 'subtitles_en.srt'}")


if __name__ == "__main__":
    main()
