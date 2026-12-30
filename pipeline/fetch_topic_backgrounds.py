from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from fetch_pd_backgrounds import (
    BG_DIR,
    CATALOG_PATH,
    USER_AGENT,
    _download_with_fallback,
    _process_to_editorial_16x9,
)

ROOT = Path(__file__).resolve().parent.parent


def _search_commons_unique(
    queries: list[str],
    used_titles: set[str],
    *,
    min_w: int = 700,
    allow_portrait: bool = False,
) -> tuple[str, str, str]:
    for q in queries:
        data = None
        for attempt in range(1, 4):
            time.sleep(2.2 * attempt)
            params = urllib.parse.urlencode({
                "action": "query",
                "generator": "search",
                "gsrnamespace": "6",
                "gsrsearch": q,
                "gsrlimit": "18",
                "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata",
                "iiurlwidth": "1920",
                "format": "json",
            })
            url = f"https://commons.wikimedia.org/w/api.php?{params}"
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=22) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                break
            except Exception as exc:
                print(f"[warn] Search '{q}' attempt {attempt}/3 failed: {exc}")
        if not data:
            continue

        pages = list(data.get("query", {}).get("pages", {}).values())
        candidates = []
        for p in pages:
            title = p.get("title", "")
            if not title or title in used_titles:
                continue
            low_t = title.lower()
            if any(bad in low_t for bad in ("logo", "icon", "flag", "map_of", "diagram", "svg", "seal", "signature")):
                continue
            ii = p.get("imageinfo", [{}])[0]
            meta = ii.get("extmetadata", {})
            lic = meta.get("LicenseShortName", {}).get("value", "")
            w, h = ii.get("width", 0), ii.get("height", 0)
            if w < min_w or h < 420:
                continue
            ratio = w / max(1, h)
            min_r = 0.60 if allow_portrait else 1.12
            if not (min_r <= ratio <= 2.45):
                continue
            if ii.get("mime") not in ("image/jpeg", "image/png"):
                continue
            if not any(ok in lic for ok in ("Public domain", "CC0", "CC BY", "CC-BY")):
                continue
            # Strongly prefer Public Domain / CC0 and landscape 16:9 ratio
            pd_bonus = -0.35 if ("Public domain" in lic or "CC0" in lic) else 0.0
            hi_bonus = -0.15 if w >= 1200 else 0.0
            score = abs(ratio - 1.778) + pd_bonus + hi_bonus
            candidates.append((score, title, ii.get("thumburl") or ii.get("url", ""), ii.get("url", "")))
        if candidates:
            candidates.sort(key=lambda x: x[0])
            _, title, thumb, orig = candidates[0]
            return title, thumb, orig
    raise RuntimeError(f"No suitable unique PD/CC image found for queries: {queries}")


def fetch_from_manifest(manifest_path: Path, force: bool = False) -> dict[str, int]:
    targets = json.loads(manifest_path.read_text(encoding="utf-8"))
    BG_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    existing: dict[str, dict] = {}
    if CATALOG_PATH.exists():
        for entry in json.loads(CATALOG_PATH.read_text(encoding="utf-8")).get("assets", []):
            existing[entry["id"]] = entry

    used_titles: set[str] = set()
    for e in existing.values():
        src = e.get("source", "")
        if "File:" in src:
            used_titles.add("File:" + src.split("File:", 1)[1].split(" (", 1)[0].strip())

    fetched = 0
    skipped = 0
    failed = 0

    for item in targets:
        aid = item["id"]
        out_path = BG_DIR / f"{aid}.png"
        if out_path.exists() and not force:
            skipped += 1
            print(f"[skip] {aid}")
            continue
        try:
            title, thumb_url, orig_url = _search_commons_unique(
                item["queries"],
                used_titles,
                min_w=item.get("min_w", 700),
                allow_portrait=bool(item.get("allow_portrait", False)),
            )
            used_titles.add(title)
            time.sleep(1.3)
            raw, used_title, src_url = _download_with_fallback([(title, thumb_url), (title, orig_url)])
            _process_to_editorial_16x9(raw, out_path)
            existing[aid] = {
                "id": aid,
                "category": "background",
                "desc": item.get("desc") or f"Archival historical image: {used_title}",
                "tags": item.get("tags", []),
                "file": out_path.relative_to(ROOT).as_posix(),
                "view_box": None,
                "baseline_y": None,
                "duration_ms": None,
                "source": f"wikimedia: {used_title} ({src_url})",
            }
            fetched += 1
            print(f"[ok] {aid} ({out_path.stat().st_size // 1024} KB) <- {used_title}")
        except Exception as exc:
            failed += 1
            print(f"[FAIL] {aid}: {exc}")

    assets_list = sorted(existing.values(), key=lambda x: (x["category"], x["id"]))
    CATALOG_PATH.write_text(
        json.dumps({"version": 2, "assets": assets_list}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Bulk fetch complete: fetched={fetched}, skipped={skipped}, failed={failed}, total_catalog={len(assets_list)}")
    return {"fetched": fetched, "skipped": skipped, "failed": failed}


def main() -> None:
    parser = argparse.ArgumentParser(description="Bulk-fetch unique Wikimedia Commons PD archival backgrounds from a JSON manifest.")
    parser.add_argument("--manifest", required=True, help="Path to JSON list of {id, queries, tags, desc}.")
    parser.add_argument("--force", action="store_true", help="Re-download existing backgrounds.")
    args = parser.parse_args()
    fetch_from_manifest(Path(args.manifest), force=args.force)


if __name__ == "__main__":
    main()
