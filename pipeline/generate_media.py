from __future__ import annotations

import argparse
import base64
import json
import os
import urllib.request
from pathlib import Path
from typing import Any

from models import StoryboardFile
from scan_assets import scan_visual_assets

ROOT = Path(__file__).resolve().parent.parent
BG_DIR = ROOT / "assets" / "backgrounds"
PROP_DIR = ROOT / "assets" / "svg" / "props"


def _load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _generate_openai_compat(prompt: str, out_path: Path, size: str = "1792x1024") -> None:
    base_url = os.environ.get("IMAGE_API_BASE", "https://api.openai.com/v1").rstrip("/")
    api_key = os.environ.get("IMAGE_API_KEY", "")
    model = os.environ.get("IMAGE_MODEL", "gpt-image-1")
    if not api_key:
        raise RuntimeError("Missing IMAGE_API_KEY in environment/.env for openai_compat backend.")

    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "size": size,
        "response_format": "b64_json",
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/images/generations",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    b64 = data["data"][0]["b64_json"]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(base64.b64decode(b64))


def _generate_gemini(prompt: str, out_path: Path) -> None:
    api_key = os.environ.get("GEMINI_API_KEY", "")
    model = os.environ.get("GEMINI_IMAGE_MODEL", "imagen-3.0-generate-002")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment/.env for gemini backend.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:predict?key={api_key}"
    payload = json.dumps({
        "instances": [{"prompt": prompt}],
        "parameters": {"sampleCount": 1, "aspectRatio": "16:9"},
    }).encode("utf-8")
    req = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    b64 = data["predictions"][0]["bytesBase64Encoded"]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(base64.b64decode(b64))


def _generate_local_comfyui(prompt: str, out_path: Path) -> None:
    server = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
    raise RuntimeError(
        f"local_comfyui adapter configured for {server}. "
        "Provide your exported API workflow JSON path in COMFYUI_WORKFLOW_JSON when running on a GPU box."
    )


def resolve_missing_media(project_id: str, backend: str | None = None) -> dict[str, Any]:
    _load_dotenv(ROOT / ".env")
    active_backend = backend or os.environ.get("IMAGE_BACKEND", "dry_run")
    sb_path = ROOT / "projects" / project_id / "storyboard.json"
    if not sb_path.exists():
        print(f"No storyboard.json found for {project_id}; nothing to generate.")
        return {"backend": active_backend, "missing": [], "generated": []}

    sb = StoryboardFile.model_validate_json(sb_path.read_text(encoding="utf-8"))
    catalog_path = ROOT / "assets" / "catalog" / "assets_catalog.json"
    existing_ids = set()
    if catalog_path.exists():
        existing_ids = {
            a["id"] for a in json.loads(catalog_path.read_text(encoding="utf-8")).get("assets", [])
        }

    missing: list[tuple[str, str, Path]] = []
    for sc in sb.scenes:
        if sc.background.kind == "image" and sc.background.asset_id:
            if sc.background.asset_id not in existing_ids:
                missing.append((
                    sc.background.asset_id,
                    f"Warm editorial gouache and vintage ink historical illustration for {sc.title or sc.id}, 16:9, no text.",
                    BG_DIR / f"{sc.background.asset_id}.png",
                ))
        for el in sc.elements:
            if el.generate_prompt and (not el.asset_id or el.asset_id not in existing_ids):
                aid = el.asset_id or f"gen_{sc.id}_{el.id}"
                missing.append((aid, el.generate_prompt, PROP_DIR / f"{aid}.png"))

    generated: list[str] = []
    for aid, prompt, out_path in missing:
        if active_backend == "dry_run":
            print(f"[dry_run] Would generate {aid} -> {out_path} | prompt={prompt[:80]}...")
            continue
        if active_backend == "openai_compat":
            _generate_openai_compat(prompt, out_path)
        elif active_backend == "gemini":
            _generate_gemini(prompt, out_path)
        elif active_backend == "local_comfyui":
            _generate_local_comfyui(prompt, out_path)
        else:
            raise ValueError(f"Unsupported IMAGE_BACKEND: {active_backend}")
        generated.append(aid)

    if generated:
        scan_visual_assets()

    return {"backend": active_backend, "missing": [m[0] for m in missing], "generated": generated}


def main() -> None:
    parser = argparse.ArgumentParser(description="Pluggable media generator for missing storyboard assets.")
    parser.add_argument("--project", required=True, help="Project ID under projects/")
    parser.add_argument(
        "--backend",
        choices=["dry_run", "openai_compat", "gemini", "local_comfyui"],
        default=None,
        help="Override IMAGE_BACKEND from .env.",
    )
    args = parser.parse_args()
    result = resolve_missing_media(args.project, args.backend)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
