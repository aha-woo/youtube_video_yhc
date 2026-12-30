# AGENTS.md — Stick-Figure Video-as-Code Pipeline (V2.1)

## 1. Mission & Channel Profile
- Format: English (`en-US`), 16:9 widescreen (`1920x1080`, `30fps`), horizontal long-form historical explainer videos targeting YouTube monetization (YPP-safe originality via varied layouts, rich backgrounds, and human script review).
- Core paradigm: **Audio-First + Generic `storyboard.json` + Persistent Local Asset Libraries + 3-Layer Remotion Engine + FFmpeg `-14 LUFS` Mixing**.
- Never hardcode episode layouts in Python or ask LLMs to guess raw millisecond timings or pixel coordinates.

## 2. Pipeline Data Flow
```
script.json (narration + chapter_card beats)
  └─▶ pipeline/generate_voice.py  ──▶ voice.wav + words.json (WordBoundary ms)
        └─▶ storyboard.json (cue_word triggers) + assets/catalog/*.json
              └─▶ pipeline/build_timeline.py (Pydantic + catalog validation) ──▶ timeline.json
                    └─▶ remotion-studio (sync assets -> render raw_video.mp4 + thumbnail.png)
                          └─▶ pipeline/mix_audio.py (BGM crossfade + sidechain duck + -14 LUFS)
                                └─▶ outputs/<id>/final_video.mp4 + thumbnail.png + preview_frames/*.png
```
Single-command orchestrator: `python pipeline/run_pipeline.py --project <video_id>` (flags: `--skip-voice`, `--skip-render`).

## 3. Repository Map & Current Assets
- `pipeline/`
  - `models.py` — Pydantic v2 schemas (`ScriptFile`, `WordsFile`, `StoryboardFile`, `TimelineFile`, `VisualAssetEntry`, `AudioAssetEntry`).
  - `generate_voice.py` — Edge-TTS synthesis (`boundary="WordBoundary"`), silence trimming, `chapter_card` silence segments, fallback to `en-US-GuyNeural`.
  - `build_timeline.py` — Generic compiler (`storyboard.json` -> `timeline.json`, `-150ms` anticipation lead, strict catalog validation, auto `sticker_outline` on image/video backgrounds). Keeps legacy fallback for `20261229_emu_war`.
  - `mix_audio.py` — Multi-mood BGM 1.5s crossfade, `sidechaincompress` ducking triggered by `voice.wav`, `loudnorm=I=-14:TP=-1.0:LRA=11`.
  - `run_pipeline.py` — End-to-end runner; syncs `assets/` + project JSON/WAV into `remotion-studio/public/`, renders video + thumbnail, mixes audio, extracts per-scene inspection PNGs.
  - `init_svg_library.py` / `init_audio_library.py` — Idempotent starter generators (`--force` to overwrite).
  - `scan_assets.py` — Scans `assets/svg/`, `assets/backgrounds/`, `assets/clips/`, `assets/sfx/`, `assets/bgm/` into `assets/catalog/*.json` without overwriting curated entries.
  - `fetch_pd_backgrounds.py` — Downloads public-domain Wikimedia Commons paintings (`1920x1080` warm parchment grade).
  - `create_demo_clip.py` — Generates animated 1080p MP4 B-roll clips from static illustrations.
  - `generate_media.py` — Pluggable image backend adapter (`IMAGE_BACKEND=dry_run|openai_compat|gemini|local_comfyui`, configured via local `.env`, template in `.env.example`).
- `remotion-studio/src/`
  - `types.ts`, `theme.ts`, `Root.tsx` (registers `StickFigureVideo`, `Thumbnail`, `LayoutShowcase`).
  - `components/`: `PaperCanvas`, `LineBoilFilter`, `BackgroundLayer`, `TransitionWrapper`, `CameraRig`, `AnimatedAsset`, `KineticText`, `WordSubtitles`.
  - `components/layouts/`: `SceneRenderer.tsx`, `HistoryLayouts.tsx`.
  - `compositions/`: `StickFigureVideo.tsx`, `VideoThumbnail.tsx`, `LayoutShowcase.tsx`.
- `assets/` (persistent & cumulative — never delete old assets):
  - **27 visual** (`assets/catalog/assets_catalog.json`): 10 character SVGs (`stick_*`), 7 prop SVGs (`prop_*`), 5 symbol SVGs (`symbol_*`), 4 PD paintings (`assets/backgrounds/bg_*.png`), 1 animated MP4 clip (`assets/clips/clip_bunny_charge.mp4`).
  - **15 audio** (`assets/catalog/audio_catalog.json`): 9 SFX (`pop`, `whoosh`, `scribble`, `thud`, `ding`, `error`, `page_turn`, `trumpet`, `drumroll`), 6 BGM loops (`curious`, `intense`, `sarcastic`, `relief`, `baroque`, `epic`).
- `projects/`
  - `20261229_emu_war/` — V1 baseline (32.2s, 6 scenes, legacy Python builder).
  - `20261229_napoleon_bunnies/` — V2 demo (61.0s, 10 scenes, generic `storyboard.json`, 4 PD paintings + dynamic clip + 2 chapter cards).
- `outputs/`
  - Rendered final MP4s, thumbnails, scene preview PNGs, and `outputs/layout_showcase/` (4 verified V2.1 layout PNGs).

## 4. Remotion Engine Specs
- **11 Layouts (`LayoutType`)**:
  - Narrative: `narrator_bg` (full-bleed painting + sticker narrator), `clip_narrator` (full-bleed `<OffthreadVideo>` + sticker narrator), `chapter_card` (editorial divider slate, silent beat).
  - Historical data/editorial: `timeline_strip` (`milestones[]`), `newspaper_flash` (`newspaper` config), `stat_counter` (`stats[]` with rolling numbers + bars).
  - Whiteboard/comedy: `whiteboard_list`, `split_compare`, `single_center`, `two_talk`, `meme_cutaway`.
- **4 Transitions**: `none`, `fade_paper`, `wipe_left`, `zoom_cut` (with optional `transition_sfx`).
- **6 Moods**: `curious`, `intense`, `sarcastic`, `relief`, `baroque`, `epic`.
- **Visual Style (`warm_paper`)**: `#F6F1E7` paper, `#FFFDF8` card, `#1C1C1E` ink, `#D94E3B` red, `#F2C94C` yellow, `#2B5B84` blue; unified SVG `viewBox="0 0 512 512"`, characters grounded at `y=455`.

## 5. Real Pitfalls & Non-Negotiable Rules
1. **Forward slashes only** (`/`) for all asset paths inside JSON files.
2. **No `<filter>` inside SVGs** — `LineBoilFilter` is applied globally in Remotion.
3. **Line Boil vs Sticker Outline** — keep `filter: url(#line-boil)` on the INNER wrapper around `<Img>` and white sticker `drop-shadow` on the OUTER wrapper (`AnimatedAsset.tsx`), otherwise Chromium glitches.
4. **Floating props omit ground shadows** — props used with `sticker_outline` (`prop_bicorne`, `prop_cage`, etc.) must not include `_shadow(...)`, or the sticker filter turns the shadow ellipse into a white saucer.
5. **Subtitle clearance** — keep stage artwork above `bottom: 180px`. `WordSubtitles.tsx` caps `holdUntil = c.endMs + 100` at beat boundaries so subtitles never bleed onto `chapter_card` scenes.
6. **`<OffthreadVideo>` encoding** — encode all clips in `assets/clips/` with `-c:v libx264 -pix_fmt yuv420p -g 15 -movflags +faststart` to avoid black/mis-seeked frames.
7. **FFmpeg `sidechaincompress`** — explicitly apply `aresample=48000,aformat=channel_layouts=stereo` on both audio branches before mixing. Python resolves FFmpeg via `imageio_ffmpeg.get_ffmpeg_exe()` (no global PATH requirement, though Homebrew `ffmpeg` works too).
8. **Wikimedia Commons User-Agent** — never use fake email strings like `contact@example.com` (triggers HTTP 403); throttle requests >= 2s to avoid HTTP 429.
9. **Mandatory visual QA** — after ANY layout/SVG/style change or video render, directly inspect the rendered PNG frames (`preview_frames/*.png`, `thumbnail.png`, or `npx remotion still` outputs) before delivering.
10. **Edge-TTS alignment** — always pass `boundary="WordBoundary"` and keep the `en-US-GuyNeural` fallback for transient close-code 1006 errors.
11. **Zod version notice** — `remotion-studio` has `zod 3.25.76` while Remotion 4 suggests `4.6.7`. Non-fatal today; align via `npx remotion add zod` when convenient.

## 6. User Collaboration Preferences
- **New episode flow**: user supplies topic -> AI drafts 3 titles/hooks + `script.json` + missing asset list for user review -> upon approval, AI compiles `storyboard.json`, fills missing assets, renders, inspects frames, and delivers.
- **Always end every reply with two concise sections**:
  - **接下来还能做的方向（建议）**
  - **目前需要你去做的内容**
- **Secrets**: never request API keys in chat; instruct user to populate local `.env` from `.env.example`.
- **Style**: concise, direct Chinese prose; verify all numbers/facts from real tool outputs; no excessive bolding or fluff.

## 7. Roadmap (Next Milestones on Mac)
1. **TTS upgrade** (user is selecting provider): wire either local `Kokoro-82M` / MLX expressive TTS + `mlx-whisper` (0 cost, commercial OK) or cloud TTS (`Google Cloud Chirp 3: HD`, `ElevenLabs`, `Fish Audio`, `MiniMax`) via `.env`.
2. **Local image backend (`mflux`)**: add 4-bit quantized `FLUX.1 Schnell` / `FLUX.2 Klein 4B` adapter inside `generate_media.py` (target 16GB unified memory).
3. **Expand layouts to 15–20**: `map_route`, `dialogue_bubbles`, `character_dossier`, `quote_card`.
4. **Speed & QA**: add low-res draft preview flag to `run_pipeline.py`, upgrade BGM library to recorded royalty-free tracks, align `zod` (`npx remotion add zod`), add automated multimodal frame QA and YouTube API upload (default `unlisted`).
