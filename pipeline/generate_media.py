from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image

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


def _generate_local_mflux(
    prompt: str,
    out_path: Path,
    *,
    seed: int | None = None,
    upscale_1080p: bool = True,
) -> None:
    mflux_bin_raw = os.environ.get(
        "MFLUX_BIN",
        str(ROOT / ".venv_mflux" / "bin" / "mflux-generate-z-image-turbo"),
    )
    mflux_bin = Path(mflux_bin_raw)
    if not mflux_bin.is_absolute():
        mflux_bin = ROOT / mflux_bin
    if not mflux_bin.exists():
        raise RuntimeError(
            f"local_mflux binary not found at {mflux_bin}. "
            "Install mflux into .venv_mflux or set MFLUX_BIN in .env."
        )

    model = os.environ.get("MFLUX_MODEL", "filipstrand/Z-Image-Turbo-mflux-4bit")
    width = os.environ.get("MFLUX_WIDTH", "1280")
    height = os.environ.get("MFLUX_HEIGHT", "720")
    steps = os.environ.get("MFLUX_STEPS", "9")
    low_ram = os.environ.get("MFLUX_LOW_RAM", "1").strip().lower() not in {"0", "false", "no"}

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(mflux_bin),
        "--model",
        model,
        "--prompt",
        prompt,
        "--width",
        str(width),
        "--height",
        str(height),
        "--steps",
        str(steps),
        "--output",
        str(out_path),
    ]
    if low_ram:
        cmd.append("--low-ram")
    if seed is not None:
        cmd.extend(["--seed", str(seed)])

    subprocess.run(cmd, check=True)
    if upscale_1080p and out_path.exists():
        with Image.open(out_path) as im:
            if im.size != (1920, 1080):
                im.convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS).save(
                    out_path, format="PNG", optimize=True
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
    seen_missing: set[str] = set()
    style_prefix = (sb.art_direction or "Cinematic documentary background illustration").strip().rstrip(".")
    for sc in sb.scenes:
        if sc.background.kind == "image" and sc.background.asset_id:
            aid = sc.background.asset_id
            if aid not in existing_ids and aid not in seen_missing:
                seen_missing.add(aid)
                bg_prompt = (
                    sc.background.generate_prompt
                    or f"{style_prefix}, depicting {sc.title or sc.id}, 16:9 widescreen composition, no text, no watermark."
                )
                missing.append((aid, bg_prompt, BG_DIR / f"{aid}.png"))
        for el in sc.elements:
            if el.generate_prompt and (not el.asset_id or el.asset_id not in existing_ids):
                aid = el.asset_id or f"gen_{sc.id}_{el.id}"
                if aid not in seen_missing:
                    seen_missing.add(aid)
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
        elif active_backend == "local_mflux":
            _generate_local_mflux(prompt, out_path)
        else:
            raise ValueError(f"Unsupported IMAGE_BACKEND: {active_backend}")
        generated.append(aid)

    if generated:
        scan_visual_assets()

    return {"backend": active_backend, "missing": [m[0] for m in missing], "generated": generated}


def main() -> None:
    parser = argparse.ArgumentParser(description="Pluggable media generator for storyboard or standalone assets.")
    parser.add_argument("--project", default=None, help="Project ID under projects/")
    parser.add_argument("--prompt", default=None, help="Standalone prompt for single-image generation")
    parser.add_argument("--out", default=None, help="Output file path when using --prompt")
    parser.add_argument("--seed", type=int, default=None, help="Optional RNG seed (for local_mflux)")
    parser.add_argument(
        "--backend",
        choices=["dry_run", "openai_compat", "gemini", "local_comfyui", "local_mflux"],
        default=None,
        help="Override IMAGE_BACKEND from .env.",
    )
    args = parser.parse_args()
    _load_dotenv(ROOT / ".env")
    if args.prompt and args.out:
        backend = args.backend or os.environ.get("IMAGE_BACKEND", "local_mflux")
        out_path = Path(args.out)
        if not out_path.is_absolute():
            out_path = ROOT / out_path
        if backend == "local_mflux":
            _generate_local_mflux(args.prompt, out_path, seed=args.seed)
        elif backend == "openai_compat":
            _generate_openai_compat(args.prompt, out_path)
        elif backend == "gemini":
            _generate_gemini(args.prompt, out_path)
        else:
            raise ValueError(f"Standalone --prompt unsupported for backend: {backend}")
        scan_visual_assets()
        print(json.dumps({"backend": backend, "output": str(out_path)}, indent=2, ensure_ascii=False))
        return
    if not args.project:
        parser.error("Provide either --project <id> or both --prompt and --out.")
    result = resolve_missing_media(args.project, args.backend)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
