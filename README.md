# Stick-Figure Video-as-Code Pipeline (V2.1)

Audio-First + Generic `storyboard.json` Compiler + 3-Layer Remotion Stage + Reusable Local Asset Libraries + FFmpeg Mixing.

## Persistent Local Libraries (`assets/`)
- `assets/svg/characters/` — Reusable stick-figure SVGs (`viewBox="0 0 512 512"`, baseline `y=455`).
- `assets/svg/props/` — Reusable props and symbols (floating props omit ground shadow so sticker outlines stay clean).
- `assets/backgrounds/` — Full-bleed 16:9 background illustrations and Wikimedia PD museum paintings.
- `assets/clips/` — Short 3–5s dynamic B-roll MP4 clips played via Remotion `<OffthreadVideo>`.
- `assets/sfx/` — Persistent SFX library (18 `.wav`, CC0 synthesized).
- `assets/bgm/` — Persistent mood-tagged BGM loops (10 moods: `curious`, `intense`, `sarcastic`, `relief`, `baroque`, `epic`, `mystery`, `somber`, `triumph`, `jazz_noir`).
- `assets/catalog/` — `assets_catalog.json` & `audio_catalog.json` (used for strict catalog validation).

## V2 Project Format (`projects/<video_id>/`)
- `script.json` — Spoken `narration` beats and silent `chapter_card` beats.
- `storyboard.json` — Content-agnostic visual blueprint using `cue_word` (no hardcoded episode Python code or manual millisecond math).
- `voice.wav`, `words.json`, `timeline.json` — Auto-generated artifacts.

## 15 Remotion Layouts
- Immersive narrative: `narrator_bg`, `clip_narrator`, `chapter_card`
- Historical data & editorial: `timeline_strip`, `newspaper_flash`, `stat_counter`, `map_route`, `character_dossier`, `quote_card`
- Whiteboard & comedy: `whiteboard_list`, `split_compare`, `single_center`, `two_talk`, `dialogue_bubbles`, `meme_cutaway`
- Transitions: `none`, `fade_paper`, `wipe_left`, `zoom_cut` with optional transition SFX.

## Common Commands

Run full pipeline:
```powershell
python pipeline/run_pipeline.py --project 20261229_napoleon_bunnies
```

Generate missing storyboard images via pluggable backend (`.env`):
```powershell
python pipeline/generate_media.py --project <video_id> --backend dry_run
```

Register newly dropped local SVG / PNG / MP4 / WAV / MP3 assets:
```powershell
python pipeline/scan_assets.py
```

Preview interactively in Remotion Studio (includes `StickFigureVideo`, `Thumbnail`, and `LayoutShowcase`):
```powershell
cd remotion-studio
npx remotion studio
```
