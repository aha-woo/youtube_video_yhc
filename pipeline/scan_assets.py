from __future__ import annotations

import json
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
VISUAL_CATALOG = ROOT / "assets" / "catalog" / "assets_catalog.json"
AUDIO_CATALOG = ROOT / "assets" / "catalog" / "audio_catalog.json"


def _probe_duration_ms(path: Path) -> int:
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as wf:
                return int(round(wf.getnframes() / wf.getframerate() * 1000))
        except Exception:
            pass
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    res = subprocess.run(
        [ffmpeg, "-i", str(path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(round((int(h) * 3600 + int(m) * 60 + float(s)) * 1000))
    return 0


def scan_visual_assets() -> int:
    VISUAL_CATALOG.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, dict] = {}
    if VISUAL_CATALOG.exists():
        for entry in json.loads(VISUAL_CATALOG.read_text(encoding="utf-8")).get("assets", []):
            existing[entry["id"]] = entry

    added = 0

    # 1. SVG characters / props / symbols
    svg_root = ROOT / "assets" / "svg"
    if svg_root.exists():
        for svg_path in sorted(svg_root.rglob("*.svg")):
            rel = svg_path.relative_to(ROOT).as_posix()
            asset_id = svg_path.stem
            if asset_id in existing:
                existing[asset_id]["file"] = rel
                continue
            if "characters" in svg_path.parts:
                category = "character"
                baseline = 455
            elif "accessories" in svg_path.parts or asset_id.startswith("acc_"):
                category = "accessory"
                baseline = None
            elif asset_id.startswith("symbol_"):
                category = "symbol"
                baseline = None
            else:
                category = "prop"
                baseline = None
            existing[asset_id] = {
                "id": asset_id,
                "category": category,
                "desc": asset_id.replace("_", " "),
                "tags": [t for t in asset_id.split("_") if t],
                "file": rel,
                "view_box": "0 0 512 512",
                "baseline_y": baseline,
                "duration_ms": None,
                "source": "user_added",
            }
            added += 1

    # 2. Full-bleed background illustrations
    bg_root = ROOT / "assets" / "backgrounds"
    if bg_root.exists():
        for img_path in sorted(bg_root.rglob("*")):
            if img_path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
                continue
            rel = img_path.relative_to(ROOT).as_posix()
            asset_id = img_path.stem
            if asset_id in existing:
                existing[asset_id]["file"] = rel
                continue
            existing[asset_id] = {
                "id": asset_id,
                "category": "background",
                "desc": asset_id.replace("_", " "),
                "tags": [t for t in asset_id.split("_") if t and t != "bg"],
                "file": rel,
                "view_box": None,
                "baseline_y": None,
                "duration_ms": None,
                "source": "generated_or_added",
            }
            added += 1

    # 3. Short dynamic B-roll video clips
    clip_root = ROOT / "assets" / "clips"
    if clip_root.exists():
        for vid_path in sorted(clip_root.rglob("*")):
            if vid_path.suffix.lower() not in {".mp4", ".webm"}:
                continue
            rel = vid_path.relative_to(ROOT).as_posix()
            asset_id = vid_path.stem
            dur = _probe_duration_ms(vid_path)
            if asset_id in existing:
                existing[asset_id]["file"] = rel
                existing[asset_id]["duration_ms"] = dur
                continue
            existing[asset_id] = {
                "id": asset_id,
                "category": "clip",
                "desc": asset_id.replace("_", " "),
                "tags": [t for t in asset_id.split("_") if t and t != "clip"],
                "file": rel,
                "view_box": None,
                "baseline_y": None,
                "duration_ms": dur,
                "source": "generated_or_added",
            }
            added += 1

    assets_list = sorted(existing.values(), key=lambda x: (x["category"], x["id"]))
    VISUAL_CATALOG.write_text(
        json.dumps({"version": 2, "assets": assets_list}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return added


def scan_audio_assets() -> int:
    AUDIO_CATALOG.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, dict] = {}
    if AUDIO_CATALOG.exists():
        for entry in json.loads(AUDIO_CATALOG.read_text(encoding="utf-8")).get("assets", []):
            existing[entry["id"]] = entry

    added = 0
    for kind in ("sfx", "bgm"):
        base = ROOT / "assets" / kind
        if not base.exists():
            continue
        for audio_path in sorted(base.rglob("*")):
            if audio_path.suffix.lower() not in {".wav", ".mp3", ".m4a", ".ogg"}:
                continue
            rel = audio_path.relative_to(ROOT).as_posix()
            asset_id = audio_path.stem
            if asset_id in existing:
                existing[asset_id]["file"] = rel
                if not existing[asset_id].get("duration_ms"):
                    existing[asset_id]["duration_ms"] = _probe_duration_ms(audio_path)
                continue
            mood = asset_id.split("_")[0] if kind == "bgm" else None
            existing[asset_id] = {
                "id": asset_id,
                "kind": kind,
                "mood": mood,
                "tags": [t for t in asset_id.split("_") if t],
                "duration_ms": _probe_duration_ms(audio_path),
                "file": rel,
                "license": "user-provided-verify-license",
                "desc": asset_id.replace("_", " "),
            }
            added += 1

    assets_list = sorted(existing.values(), key=lambda x: (x["kind"], x["id"]))
    AUDIO_CATALOG.write_text(
        json.dumps({"version": 2, "assets": assets_list}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return added


def main() -> None:
    va = scan_visual_assets()
    aa = scan_audio_assets()
    print(f"Asset scan complete: new_visual={va}, new_audio={aa}")


if __name__ == "__main__":
    main()
