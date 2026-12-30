from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
import time
import urllib.request
import wave
from pathlib import Path

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
BGM_DIR = ROOT / "assets" / "bgm"
CATALOG_PATH = ROOT / "assets" / "catalog" / "audio_catalog.json"
CREDITS_PATH = BGM_DIR / "CREDITS_CC_BY.txt"
USER_AGENT = "StickFigureHistoryDemo/2.3 (educational local tool)"

# Verified Kevin MacLeod (incompetech.com) real-instrument studio tracks — CC BY 4.0
# Standard YouTube description credit:
#   Music by Kevin MacLeod (incompetech.com)
#   Licensed under Creative Commons: By Attribution 4.0 License
#   http://creativecommons.org/licenses/by/4.0/
BGM_SOURCES: list[dict] = [
    {
        "id": "curious_pizzicato_01",
        "mood": "curious",
        "title": "Investigations",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Investigations.mp3",
        "tags": ["recorded", "pizzicato", "curious", "explainer", "history"],
        "desc": "Kevin MacLeod - Investigations (CC BY 4.0). Playful acoustic bass & marimba for curious setups.",
    },
    {
        "id": "sarcastic_quirky_01",
        "mood": "sarcastic",
        "title": "Scheming Weasel (faster version)",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Scheming%20Weasel%20%28faster%20version%29.mp3",
        "tags": ["recorded", "quirky", "comedy", "irony", "sarcastic"],
        "desc": "Kevin MacLeod - Scheming Weasel (CC BY 4.0). Classic cheeky acoustic comedy cue for absurd twists.",
    },
    {
        "id": "mystery_detective_01",
        "mood": "mystery",
        "title": "Sneaky Snitch",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Sneaky%20Snitch.mp3",
        "tags": ["recorded", "mystery", "pizzicato", "intrigue", "dossier"],
        "desc": "Kevin MacLeod - Sneaky Snitch (CC BY 4.0). Crisp pizzicato strings & xylophone for intrigue and dossiers.",
    },
    {
        "id": "jazz_noir_01",
        "mood": "jazz_noir",
        "title": "Lobby Time",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Lobby%20Time.mp3",
        "tags": ["recorded", "jazz", "noir", "piano", "1920s", "finance"],
        "desc": "Kevin MacLeod - Lobby Time (CC BY 4.0). Smooth acoustic jazz piano, upright bass & brushed drums.",
    },
    {
        "id": "baroque_harpsichord_01",
        "mood": "baroque",
        "title": "Harlequin",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Harlequin.mp3",
        "tags": ["recorded", "baroque", "harpsichord", "europe", "1800s"],
        "desc": "Kevin MacLeod - Harlequin (CC BY 4.0). Lively harpsichord & period strings for historical storytelling.",
    },
    {
        "id": "epic_tension_01",
        "mood": "epic",
        "title": "Volatile Reaction",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Volatile%20Reaction.mp3",
        "tags": ["recorded", "epic", "orchestra", "empire", "intro"],
        "desc": "Kevin MacLeod - Volatile Reaction (CC BY 4.0). Full cinematic orchestral percussion & strings.",
    },
    {
        "id": "intense_march_01",
        "mood": "intense",
        "title": "The Descent",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/The%20Descent.mp3",
        "tags": ["recorded", "intense", "tension", "drama", "conflict"],
        "desc": "Kevin MacLeod - The Descent (CC BY 4.0). Driving cinematic tension strings & low percussion.",
    },
    {
        "id": "somber_strings_01",
        "mood": "somber",
        "title": "Heartbreaking",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Heartbreaking.mp3",
        "tags": ["recorded", "somber", "strings", "piano", "tragedy"],
        "desc": "Kevin MacLeod - Heartbreaking (CC BY 4.0). Warm expressive acoustic piano & strings for serious beats.",
    },
    {
        "id": "relief_warm_01",
        "mood": "relief",
        "title": "Carefree",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Carefree.mp3",
        "tags": ["recorded", "warm", "ukulele", "outro", "resolve"],
        "desc": "Kevin MacLeod - Carefree (CC BY 4.0). Warm acoustic guitar/ukulele & glockenspiel for uplifting outros.",
    },
    {
        "id": "triumph_brass_01",
        "mood": "triumph",
        "title": "Fanfare for Space",
        "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Fanfare%20for%20Space.mp3",
        "tags": ["recorded", "triumph", "brass", "victory", "discovery"],
        "desc": "Kevin MacLeod - Fanfare for Space (CC BY 4.0). Bright heroic brass & strings for breakthroughs and wins.",
    },
]


def _wav_duration_ms(path: Path) -> int:
    with wave.open(str(path), "rb") as wf:
        return int(round(wf.getnframes() / wf.getframerate() * 1000))


def _download_and_master(url: str, out_wav: Path, ffmpeg_exe: str, max_seconds: int = 55) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=45) as resp:
        mp3_bytes = resp.read()

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tmp.write(mp3_bytes)
        tmp_path = Path(tmp.name)

    try:
        # Trim leading dead air, cap to clean ~55s loop, warm speech-safe EQ & -18 LUFS bed leveling
        af = (
            "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.1,"
            f"atrim=0:{max_seconds},"
            "asetpts=PTS-STARTPTS,"
            "highpass=f=45,lowpass=f=6800,"
            "afade=t=in:st=0:d=0.6,"
            f"afade=t=out:st={max_seconds - 1.5}:d=1.5,"
            "loudnorm=I=-18:TP=-2.0:LRA=9"
        )
        res = subprocess.run(
            [
                ffmpeg_exe, "-y",
                "-i", str(tmp_path),
                "-af", af,
                "-ar", "48000",
                "-ac", "2",
                "-sample_fmt", "s16",
                str(out_wav),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
        )
        if res.returncode != 0:
            raise RuntimeError(f"FFmpeg BGM mastering failed for {out_wav.name}:\n{res.stderr[:500]}")
        return _wav_duration_ms(out_wav)
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Upgrade local BGM library with real-instrument CC BY 4.0 recordings.")
    parser.add_argument("--force", action="store_true", help="Re-download and overwrite existing BGM WAV files.")
    args = parser.parse_args()

    BGM_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    existing: dict[str, dict] = {}
    if CATALOG_PATH.exists():
        for entry in json.loads(CATALOG_PATH.read_text(encoding="utf-8")).get("assets", []):
            existing[entry["id"]] = entry

    upgraded = 0
    credit_lines = [
        "YouTube Description Music Credits (CC BY 4.0 — paste into video description):",
        "----------------------------------------------------------------------------",
    ]
    for item in BGM_SOURCES:
        out_wav = BGM_DIR / f"{item['id']}.wav"
        cur_lic = existing.get(item["id"], {}).get("license", "")
        if out_wav.exists() and not args.force and "CC-BY-4.0" in cur_lic:
            dur_ms = _wav_duration_ms(out_wav)
            print(f"[skip] {out_wav.name} already upgraded ({dur_ms}ms)")
        else:
            print(f"[fetch] {item['mood']:10s} -> {item['title']} ...")
            dur_ms = _download_and_master(item["url"], out_wav, ffmpeg_exe)
            upgraded += 1
            time.sleep(0.5)

        existing[item["id"]] = {
            "id": item["id"],
            "kind": "bgm",
            "mood": item["mood"],
            "tags": item["tags"],
            "duration_ms": dur_ms,
            "file": out_wav.relative_to(ROOT).as_posix(),
            "license": "CC-BY-4.0 (Kevin MacLeod / incompetech.com)",
            "desc": item["desc"],
        }
        credit_lines.append(f'"{item["title"]}" — Kevin MacLeod (incompetech.com)')

    credit_lines.extend([
        "Licensed under Creative Commons: By Attribution 4.0 License",
        "http://creativecommons.org/licenses/by/4.0/",
        "",
    ])
    CREDITS_PATH.write_text("\n".join(credit_lines), encoding="utf-8")

    assets_list = sorted(existing.values(), key=lambda x: (x["kind"], x["id"]))
    CATALOG_PATH.write_text(
        json.dumps({"version": 2, "assets": assets_list}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Real-instrument BGM upgrade complete: upgraded={upgraded}, total_audio={len(assets_list)}")
    print(f"Attribution credits saved to: {CREDITS_PATH}")


if __name__ == "__main__":
    main()
