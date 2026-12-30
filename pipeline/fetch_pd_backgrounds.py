from __future__ import annotations

import argparse
import io
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BG_DIR = ROOT / "assets" / "backgrounds"
CATALOG_PATH = ROOT / "assets" / "catalog" / "assets_catalog.json"
USER_AGENT = "StickFigureHistoryDemo/2.0 (educational local tool)"

W, H = 1920, 1080


def _http_get(url: str, timeout: int = 25) -> bytes:
    clean_url = url.split("?")[0]
    req = urllib.request.Request(clean_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _lookup_original_url(file_title: str) -> str | None:
    query = urllib.parse.urlencode({
        "action": "query",
        "titles": file_title,
        "prop": "imageinfo",
        "iiprop": "url",
        "format": "json",
    })
    url = f"https://commons.wikimedia.org/w/api.php?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    for page in data.get("query", {}).get("pages", {}).values():
        ii = page.get("imageinfo", [{}])[0]
        if ii.get("url"):
            return ii["url"]
    return None


def _search_commons_pd(queries: list[str]) -> tuple[str, str, str]:
    for q in queries:
        time.sleep(2.0)
        params = urllib.parse.urlencode({
            "action": "query",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrsearch": q,
            "gsrlimit": "12",
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": "1920",
            "format": "json",
        })
        url = f"https://commons.wikimedia.org/w/api.php?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            print(f"[warn] Search '{q}' failed: {exc}")
            continue

        pages = list(data.get("query", {}).get("pages", {}).values())
        # Prefer wide landscape paintings
        candidates = []
        for p in pages:
            ii = p.get("imageinfo", [{}])[0]
            meta = ii.get("extmetadata", {})
            lic = meta.get("LicenseShortName", {}).get("value", "")
            w, h = ii.get("width", 0), ii.get("height", 0)
            ratio = w / max(1, h)
            if w >= 1000 and 1.15 <= ratio <= 2.2 and "Public domain" in lic and ii.get("mime") in ("image/jpeg", "image/png"):
                score = abs(ratio - 1.778)
                candidates.append((score, p.get("title", ""), ii.get("thumburl") or ii.get("url", ""), ii.get("url", "")))
        if candidates:
            candidates.sort(key=lambda x: x[0])
            _, title, thumb, orig = candidates[0]
            return title, thumb, orig
    raise RuntimeError(f"Could not find suitable PD painting for queries: {queries}")


def _process_to_editorial_16x9(img_bytes: bytes, out_path: Path) -> None:
    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    img = ImageOps.fit(img, (W, H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))

    # Subtle cohesive warm parchment grading
    img = ImageEnhance.Color(img).enhance(0.92)
    img = ImageEnhance.Contrast(img).enhance(1.06)
    arr = np.asarray(img, dtype=np.float32)

    # Gentle warm tint blend
    warm = np.array([246.0, 236.0, 212.0], dtype=np.float32)
    arr = arr * 0.91 + warm * 0.09

    # Subtle radial vignette for documentary depth
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.58)
    ny = (yy - H * 0.48) / (H * 0.62)
    dist = np.sqrt(nx * nx + ny * ny)
    vignette = np.clip(1.0 - np.maximum(0.0, dist - 0.55) * 0.34, 0.68, 1.0)
    arr *= vignette[..., None]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB").save(out_path, format="PNG", optimize=True)


def _download_with_fallback(candidates: list[tuple[str, str]]) -> tuple[bytes, str, str]:
    last_err: Exception | None = None
    for title, url in candidates:
        for attempt_url in [url, _lookup_original_url(title) if title else None]:
            if not attempt_url:
                continue
            try:
                raw = _http_get(attempt_url)
                return raw, title, attempt_url.split("?")[0]
            except Exception as exc:
                last_err = exc
                print(f"[warn] Download failed ({attempt_url[:80]}...): {exc}")
                time.sleep(2.0)
    raise RuntimeError(f"All download candidates failed. Last error: {last_err}")


TARGETS = [
    {
        "id": "bg_1807_tilsit_camp",
        "desc": "Nicolas Gosse (1807) - Napoleon receives the Queen of Prussia at Tilsit (Public Domain, Wikimedia Commons).",
        "tags": ["napoleon", "1807", "tilsit", "history", "painting", "camp"],
        "candidates": [
            (
                "File:Nicolas Gosse - Napoleon receives the Queen of Prussia at Tilsit, July 6, 1807.jpg",
                "https://upload.wikimedia.org/wikipedia/commons/c/c2/Nicolas_Gosse_-_Napoleon_receives_the_Queen_of_Prussia_at_Tilsit%2C_July_6%2C_1807.jpg",
            ),
            (
                "File:Napoleon - The Raft at Tilsit cph.3b19442.jpg",
                "https://upload.wikimedia.org/wikipedia/commons/c/cb/Napoleon_-_The_Raft_at_Tilsit_cph.3b19442.jpg",
            ),
        ],
    },
    {
        "id": "bg_french_estate_meadow",
        "desc": "Pierre Patel (1668) - Chateau de Versailles estate gardens painting (Public Domain, Wikimedia Commons).",
        "tags": ["france", "chateau", "estate", "meadow", "history", "painting"],
        "candidates": [
            (
                "File:Chateau de Versailles 1668 Pierre PatelFXD.jpg",
                "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/44/Chateau_de_Versailles_1668_Pierre_PatelFXD.jpg/1920px-Chateau_de_Versailles_1668_Pierre_PatelFXD.jpg",
            ),
            (
                "File:Chateau de Versailles 1668 Pierre Patel.jpg",
                "https://upload.wikimedia.org/wikipedia/commons/0/04/Chateau_de_Versailles_1668_Pierre_Patel.jpg",
            ),
        ],
    },
    {
        "id": "bg_bunny_stampede",
        "desc": "Elihu Vedder (1878) - The Young Marsyas Charming the Hares (Public Domain, Wikimedia Commons).",
        "tags": ["rabbits", "hares", "bunnies", "meadow", "painting"],
        "candidates": [
            (
                "File:Elihu Vedder - The Young Marsyas Charming the Hares (1878).jpg",
                "https://thumb.wikimedia.org/wikipedia/commons/thumb/5/58/Elihu_Vedder_-_The_Young_Marsyas_Charming_the_Hares_%281878%29.jpg/1920px-Elihu_Vedder_-_The_Young_Marsyas_Charming_the_Hares_%281878%29.jpg",
            ),
            (
                "File:Leonard Knyff - Black Game, Rabbits, and Swallows in a Park - Google Art Project.jpg",
                "https://thumb.wikimedia.org/wikipedia/commons/thumb/5/52/Leonard_Knyff_-_Black_Game%2C_Rabbits%2C_and_Swallows_in_a_Park_-_Google_Art_Project.jpg/1920px-Leonard_Knyff_-_Black_Game%2C_Rabbits%2C_and_Swallows_in_a_Park_-_Google_Art_Project.jpg",
            ),
        ],
    },
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch public-domain Wikimedia Commons historical paintings as 16:9 backgrounds.")
    parser.add_argument("--force", action="store_true", help="Re-download existing backgrounds.")
    args = parser.parse_args()

    BG_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, dict] = {}
    if CATALOG_PATH.exists():
        for entry in json.loads(CATALOG_PATH.read_text(encoding="utf-8")).get("assets", []):
            existing[entry["id"]] = entry

    fetched = 0
    for item in TARGETS:
        out_path = BG_DIR / f"{item['id']}.png"
        if out_path.exists() and not args.force:
            print(f"Skipping existing {out_path.name}")
            continue
        raw, title, src_url = _download_with_fallback(item["candidates"])
        _process_to_editorial_16x9(raw, out_path)
        existing[item["id"]] = {
            "id": item["id"],
            "category": "background",
            "desc": item["desc"],
            "tags": item["tags"],
            "file": out_path.relative_to(ROOT).as_posix(),
            "view_box": None,
            "baseline_y": None,
            "duration_ms": None,
            "source": f"wikimedia-pd: {title} ({src_url})",
        }
        print(f"Saved {out_path.name} ({out_path.stat().st_size // 1024} KB) from {title}")
        fetched += 1
        time.sleep(2.0)

    # 4th painting: Napoleon retreat / historic carriage via live PD search
    retreat_id = "bg_carriage_retreat"
    retreat_path = BG_DIR / f"{retreat_id}.png"
    if not retreat_path.exists() or args.force:
        title, thumb_url, orig_url = _search_commons_pd([
            "Meissonier 1814 Napoleon",
            "Napoleon retreat Russia painting",
            "royal carriage painting landscape",
        ])
        raw, used_title, src_url = _download_with_fallback([(title, thumb_url), (title, orig_url)])
        _process_to_editorial_16x9(raw, retreat_path)
        existing[retreat_id] = {
            "id": retreat_id,
            "category": "background",
            "desc": f"Public domain historical retreat/campaign painting: {used_title}",
            "tags": ["napoleon", "retreat", "carriage", "campaign", "history", "painting"],
            "file": retreat_path.relative_to(ROOT).as_posix(),
            "view_box": None,
            "baseline_y": None,
            "duration_ms": None,
            "source": f"wikimedia-pd: {used_title} ({src_url})",
        }
        print(f"Saved {retreat_path.name} ({retreat_path.stat().st_size // 1024} KB) from {used_title}")
        fetched += 1
    else:
        print(f"Skipping existing {retreat_path.name}")

    assets_list = sorted(existing.values(), key=lambda x: (x["category"], x["id"]))
    CATALOG_PATH.write_text(
        json.dumps({"version": 2, "assets": assets_list}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"PD backgrounds complete: fetched={fetched}, total_catalog={len(assets_list)}")


if __name__ == "__main__":
    main()
