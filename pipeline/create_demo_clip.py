from __future__ import annotations

import argparse
import math
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC_IMG = ROOT / "assets" / "backgrounds" / "bg_bunny_stampede.png"
OUT_CLIP = ROOT / "assets" / "clips" / "clip_bunny_charge.mp4"

W, H = 1920, 1080
FPS = 30
DURATION_S = 4.5
TOTAL_FRAMES = int(FPS * DURATION_S)


def _draw_motion_overlay(frame_idx: int, rng: np.random.Generator, dust: np.ndarray) -> Image.Image:
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    cx, cy = W * 0.5, H * 0.52
    # Radial comic speed lines (subtle, warm parchment ink feel)
    num_lines = 28
    for i in range(num_lines):
        angle = (i / num_lines) * 2.0 * math.pi + math.sin(frame_idx * 0.25 + i) * 0.04
        phase = ((frame_idx * 0.14 + i * 0.37) % 1.0)
        r_inner = 560 + phase * 180
        r_outer = r_inner + 260 + (i % 3) * 90
        x1 = cx + math.cos(angle) * r_inner
        y1 = cy + math.sin(angle) * r_inner * 0.65
        x2 = cx + math.cos(angle) * r_outer
        y2 = cy + math.sin(angle) * r_outer * 0.65
        alpha = int(115 * (1.0 - abs(phase - 0.5) * 1.4))
        alpha = max(25, min(125, alpha))
        color = (255, 248, 224, alpha) if i % 2 == 0 else (40, 28, 20, alpha // 2)
        draw.line([(x1, y1), (x2, y2)], fill=color, width=3 if i % 3 else 5)

    # Drifting golden dust motes flying outward
    for m in dust:
        ang, speed, dist0, rad, alpha0 = m
        d = (dist0 + frame_idx * speed) % 1150.0
        px = cx + math.cos(ang) * d
        py = cy + math.sin(ang) * d * 0.62
        scale = 0.6 + (d / 1150.0) * 1.6
        r = rad * scale
        a = int(alpha0 * min(1.0, d / 160.0) * max(0.0, 1.0 - d / 1250.0))
        if a > 8 and -50 < px < W + 50 and -50 < py < H + 50:
            draw.ellipse([px - r, py - r, px + r, py + r], fill=(246, 225, 168, a))

    return overlay


def build_clip(src_path: Path = SRC_IMG, out_path: Path = OUT_CLIP, force: bool = False) -> None:
    if out_path.exists() and not force:
        print(f"Demo clip already exists (skipping): {out_path}")
        return
    if not src_path.exists():
        raise FileNotFoundError(f"Source background missing: {src_path}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    base = Image.open(src_path).convert("RGB")
    # Upscale source canvas slightly so smooth zoompan stays razor-sharp
    bw, bh = 2304, 1296
    src_ratio = base.width / base.height
    dst_ratio = bw / bh
    if src_ratio > dst_ratio:
        new_h = bh
        new_w = int(round(bh * src_ratio))
    else:
        new_w = bw
        new_h = int(round(bw / src_ratio))
    base_hi = base.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - bw) // 2
    top = (new_h - bh) // 2
    base_hi = base_hi.crop((left, top, left + bw, top + bh))

    rng = np.random.default_rng(1807)
    dust = np.stack([
        rng.uniform(0, 2 * math.pi, 48),
        rng.uniform(11.0, 24.0, 48),
        rng.uniform(60.0, 980.0, 48),
        rng.uniform(4.0, 11.0, 48),
        rng.uniform(60.0, 145.0, 48),
    ], axis=1)

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe, "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{W}x{H}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "22",
        "-pix_fmt", "yuv420p",
        "-g", "15",
        "-movflags", "+faststart",
        str(out_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    for f in range(TOTAL_FRAMES):
        p = f / max(1, TOTAL_FRAMES - 1)
        # Smooth accelerating charge zoom + subtle hoof/paw rumble
        zoom = 1.0 + 0.19 * (p ** 1.25)
        rumble_x = math.sin(f * 1.4) * (4.0 + 6.0 * p)
        rumble_y = math.cos(f * 2.1) * (3.5 + 5.0 * p)

        crop_w = int(round(bw / zoom))
        crop_h = int(round(bh / zoom))
        cx = bw * 0.5 + rumble_x - crop_w * 0.5
        cy = bh * (0.50 + 0.03 * p) + rumble_y - crop_h * 0.5
        cx = max(0, min(bw - crop_w, cx))
        cy = max(0, min(bh - crop_h, cy))

        frame = base_hi.crop((int(cx), int(cy), int(cx) + crop_w, int(cy) + crop_h)).resize(
            (W, H), Image.Resampling.BILINEAR
        ).convert("RGBA")

        overlay = _draw_motion_overlay(f, rng, dust)
        composited = Image.alpha_composite(frame, overlay).convert("RGB")
        proc.stdin.write(composited.tobytes())

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    code = proc.wait()
    if code != 0:
        raise RuntimeError(f"FFmpeg clip encoding failed (exit {code}):\n{stderr}")

    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"Dynamic B-roll clip ready: {out_path} ({size_mb:.2f} MB, {DURATION_S:.1f}s, {W}x{H}@{FPS}fps)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create dynamic animated B-roll MP4 clip from background illustration.")
    parser.add_argument("--force", action="store_true", help="Regenerate clip even if present.")
    args = parser.parse_args()
    build_clip(force=args.force)


if __name__ == "__main__":
    main()
