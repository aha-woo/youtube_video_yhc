# AGENTS.md — Stick-Figure Video-as-Code Pipeline (V2.3)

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
Single-command orchestrator: `python pipeline/run_pipeline.py --project <video_id>` (flags: `--skip-voice`, `--skip-render`, `--tts-backend auto|elevenlabs|edge_tts`, `--draft`, `--burn-subtitles`). Default widescreen render omits hardcoded subtitles and auto-exports YouTube-ready `outputs/<id>/subtitles_en.srt`.

## 3. Repository Map & Current Assets
- `pipeline/`
  - `models.py` — Pydantic v2 schemas (`ScriptFile`, `WordsFile`, `StoryboardFile`, `TimelineFile`, `VisualAssetEntry`, `AudioAssetEntry`).
  - `generate_voice.py` — Dual-engine TTS (`TTS_BACKEND=auto|elevenlabs|edge_tts` via `.env`): ElevenLabs `/with-timestamps` (Brian `nPczCjzI2devNBz1zQrb`, default `ELEVENLABS_SPEED=0.96`, `previous_text`/`next_text` prosody, 3x retry, per-beat `.tts_cache/` hash cache) + Edge-TTS (`boundary="WordBoundary"`, `en-US-GuyNeural` fallback, 3x backoff retry for free drafts).
  - `export_subtitles.py` — Generates YouTube-ready external `.srt` subtitles (`outputs/<id>/subtitles_en.srt`) from `words.json` (clean 2-line wrapping, non-overlapping cues, supports multi-language upload workflows).
  - `fetch_real_bgm.py` — Downloads & masters 10 real-instrument CC BY 4.0 Kevin MacLeod studio BGM loops into `assets/bgm/` with `CREDITS_CC_BY.txt`.
  - `build_timeline.py` — Generic compiler (`storyboard.json` -> `timeline.json`, `-150ms` anticipation lead, strict catalog validation, auto `sticker_outline` on image/video backgrounds). Keeps legacy fallback for `20261229_emu_war`.
  - `mix_audio.py` — Multi-mood BGM 1.5s crossfade, `sidechaincompress` ducking triggered by `voice.wav`, `loudnorm=I=-14:TP=-1.0:LRA=11`.
  - `run_pipeline.py` — End-to-end runner; syncs `assets/` + project JSON/WAV into `remotion-studio/public/`, renders video + thumbnail, mixes audio, extracts per-scene inspection PNGs.
  - `init_svg_library.py` / `init_audio_library.py` — Idempotent starter generators (`--force` to overwrite).
  - `scan_assets.py` — Scans `assets/svg/`, `assets/backgrounds/`, `assets/clips/`, `assets/sfx/`, `assets/bgm/` into `assets/catalog/*.json` without overwriting curated entries.
  - `fetch_pd_backgrounds.py` — Downloads public-domain Wikimedia Commons paintings (`1920x1080` warm parchment grade).
  - `create_demo_clip.py` — Generates animated 1080p MP4 B-roll clips from static illustrations.
  - `generate_media.py` — Pluggable image backend adapter (`IMAGE_BACKEND=dry_run|local_mflux|openai_compat|gemini|local_comfyui`, configured via local `.env`, template in `.env.example`). Verified local Apple Silicon `local_mflux` (`filipstrand/Z-Image-Turbo-mflux-4bit` in isolated `.venv_mflux/`, `--low-ram`, ~4.15 GB MLX / ~5.14 GB total RAM, 0 swaps, ~53s per 1280×720 editorial painting, auto-upscaled to 1920×1080).
- `remotion-studio/src/`
  - `types.ts`, `theme.ts`, `Root.tsx` (registers `StickFigureVideo`, `Thumbnail`, `LayoutShowcase`).
  - `components/`: `PaperCanvas`, `LineBoilFilter`, `BackgroundLayer`, `TransitionWrapper`, `CameraRig`, `AnimatedAsset`, `KineticText`, `WordSubtitles`.
  - `components/layouts/`: `SceneRenderer.tsx`, `HistoryLayouts.tsx`.
  - `compositions/`: `StickFigureVideo.tsx`, `VideoThumbnail.tsx`, `LayoutShowcase.tsx`.
- `assets/` (persistent & cumulative — never delete old assets):
  - **46 visual** (`assets/catalog/assets_catalog.json`): 12 character SVGs (`stick_*`), 6 overlay theme accessories (`acc_straw_hat`, `acc_top_hat`, `acc_crown`, `acc_detective_hat`, `acc_beret`, `acc_sunglasses` — stackable onto any character via `accessory`), 11 prop SVGs (`prop_*`), 5 symbol SVGs (`symbol_*`), 10 backgrounds (`assets/backgrounds/bg_*.png`), 2 animated MP4 clips (`clip_bunny_charge.mp4`, `clip_1904_dust_storm.mp4`).
  - **28 audio** (`assets/catalog/audio_catalog.json`): 18 warm organic SFX (`0.16–0.20` gentle documentary mix), 10 real-instrument CC BY 4.0 BGM loops (`curious`, `intense`, `sarcastic`, `relief`, `baroque`, `epic`, `mystery`, `somber`, `triumph`, `jazz_noir` + `assets/bgm/CREDITS_CC_BY.txt`).
- `projects/`
  - `20261229_emu_war/` — V1 baseline (32.2s, 6 scenes, legacy Python builder).
  - `20261229_napoleon_bunnies/` — V2 demo (61.0s, 10 scenes, generic `storyboard.json`, 4 PD paintings + dynamic clip + 2 chapter cards).
  - `20261230_1904_marathon/` — V2.2 long-form flagship (8m50s, 44 scenes, all 15 layouts & 10 moods, ElevenLabs Brian voiceover, Nano Banana + 1904 PD archival hybrid backgrounds).
- `outputs/`
  - Rendered final MP4s, thumbnails, scene preview PNGs, and `outputs/layout_showcase/` (8 verified V2.2 layout PNGs).

## 4. Remotion Engine Specs
- **15 Layouts (`LayoutType`)**:
  - Narrative: `narrator_bg` (full-bleed painting + sticker narrator), `clip_narrator` (full-bleed `<OffthreadVideo>` + sticker narrator), `chapter_card` (editorial divider slate, silent beat).
  - Historical data/editorial: `timeline_strip` (`milestones[]`), `newspaper_flash` (`newspaper` config), `stat_counter` (`stats[]` with rolling numbers + bars), `map_route` (`map_route` campaign/journey map), `character_dossier` (`dossier` archival folder profile), `quote_card` (`quote` primary-source pull quote).
  - Whiteboard/comedy: `whiteboard_list`, `split_compare`, `single_center`, `two_talk`, `dialogue_bubbles` (`dialogue[]` comic banter), `meme_cutaway`.
- **4 Transitions**: `none`, `fade_paper`, `wipe_left`, `zoom_cut` (with optional `transition_sfx`).
- **10 Moods**: `curious`, `intense`, `sarcastic`, `relief`, `baroque`, `epic`, `mystery`, `somber`, `triumph`, `jazz_noir`.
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
11. **Zod & PaperCanvas speed** — `zod` is aligned to `4.6.7`, and `PaperCanvas.tsx` uses a pre-baked static grain tile (`remotion-studio/src/assets/paper_grain_tile.png`) instead of per-frame full-screen SVG `feTurbulence`.
12. **Visual variety floor for 8-min videos** — prepare **18–25 distinct backgrounds / archival photos / period plates** per 8-minute episode (never reuse any single background more than 2x); vary character framing with `scale` (`0.7` wide to `1.4` close-up), `y_offset`, and theme `accessory` hats (`acc_*`) so viewers never feel stick-figure fatigue.
13. **Long-form pacing & external subtitles** — use relaxed documentary speech speed (`ELEVENLABS_SPEED=0.96`, generous `400–600ms` pauses after jokes/twists); keep widescreen YouTube renders free of hardcoded subtitles by default (`showSubtitles: false`) and deliver separate `.srt` files (`subtitles_en.srt`, plus optional translated `.srt` tracks) for YouTube Studio multi-language CC upload.
14. **Built-in Nano Banana concurrency & quota** — invoke `image-generator` **serially (1 at a time)**, never 5+ in parallel (burst HTTP 429). Rolling quota is ~3 images per ~5h window; pair 2–3 Nano Banana hero illustrations with bulk Wikimedia Commons PD archival photos/paintings (or local `mflux` / API image gen) to easily hit 18–25 unique visuals.
15. **Per-beat TTS caching** — `generate_voice.py` caches ElevenLabs and Edge-TTS beats under `projects/<id>/.tts_cache/` (gitignored) by content+voice+model+speed hash so single-beat tweaks never re-bill or re-fetch unchanged lines.
16. **Gate 4 keyframe QA before full render** — ALWAYS render `thumbnail.png` + 6–8 representative keyframes first and inspect them before starting the full 8-minute render.
17. **High-CTR YouTube Thumbnail Rules (`VideoThumbnail.tsx` + `storyboard.json`)** — Design for 0.5-second mobile feed legibility and curiosity gap:
    - *Show the object, write the conflict*: never repeat what the background photo already depicts (e.g. if the Eiffel Tower is visible, write `HE SOLD IT / TWICE?!`, not `SOLD THE / EIFFEL TOWER`).
    - *No dry date/place labels*: replace textbook eyebrows (`1925 PARIS`) with escalation/curiosity triggers (`NOT ONCE...`, `HE OWNED $0`, `100% REAL`); keep `title_line2` short (`<= 7` chars) so `VideoThumbnail.tsx` scales it to `158px`, and put a crisp twist in the high-contrast yellow/black `tag` (`48px`, e.g. `FOR SCRAP!`).
    - *Title + thumbnail complementarity*: thumbnail triggers emotional shock; YouTube title supplies searchable context (avoid verbatim duplication).
    - *Non-redundant visual storytelling*: pair the archival hero background with a contrasting story prop (`prop_money_suitcase`, etc., not a duplicate icon of the background) and optional `left_accessory` (`acc_*`) inside the unified sticker cutout.
18. **Traffic & Retention Script Architecture (15s Hook + Open Loops)**:
    - *0–15s Hook*: validate the thumbnail promise within 5 seconds and drop straight into the sharpest contradiction, absurd consequence, or curiosity question — never open with chronological biography (`"Born in..."` starts in Act 1). Vary hook structures across episodes (disbelief question, absurd number contrast, ironic twist, cold-open cliffhanger) so openings stay fresh.
    - *Mid-roll re-hooks (every 60–90s)*: close each act/beat cluster with an unanswered escalation question or twist right before chapter cards to protect Average View Duration (AVD); keep every act escalating stakes rather than listing flat encyclopedia facts.

## 6. User Collaboration Preferences
- **5-Gate Long-Form Episode Flow** (stop for user confirmation at each gate):
  - **Gate 1**: Topic + 3 title/hook candidates + TTS strategy (draft Edge-TTS vs direct ElevenLabs).
  - **Gate 2**: Full `script.json` (with concise Chinese act-by-act rundown + word/char/duration estimate) + missing visual asset list.
  - **Gate 3**: Generated backgrounds/SVGs/clips + draft/test audio inspection.
  - **Gate 4**: Compiled `storyboard.json` + `timeline.json` (verify 0 missed cue words) + `thumbnail.png` + 6–8 representative keyframes visual QA.
  - **Gate 5**: Full 1080p render + FFmpeg `-14 LUFS` mix + scene preview frame QA + self-iteration learnings written back to `AGENTS.md` / pipeline.
- **Always end every reply with two concise sections**:
  - **接下来还能做的方向（建议）**
  - **目前需要你去做的内容**
- **Secrets**: never request API keys in chat; instruct user to populate local `.env` from `.env.example` (remind user to open via `open -a TextEdit` or Finder `Cmd+Shift+.` if chat preview is read-only).
- **Style**: concise, direct Chinese prose; verify all numbers/facts from real tool outputs; no excessive bolding or fluff.

## 7. Roadmap (Next Milestones on Mac)
1. **Rich visual expansion (18–25 images/episode)**: build a topic-driven Wikimedia Commons bulk archival collector + optional local `mflux` 4-bit FLUX / API adapter so 8-minute episodes easily pull 20+ distinct historical visuals; expand stick-figure poses & theme accessories (`acc_*`).
2. **Multi-language `.srt` pipeline**: extend `export_subtitles.py` to output `subtitles_zh.srt` / `subtitles_es.srt` alongside `subtitles_en.srt` for one-click YouTube multi-language CC upload.
3. **Optional alt TTS**: wire `qianwen-audio-tts` (installed globally at `~/.gemini/config/skills/qianwen-audio-tts`) if desired.
4. **Distribution & QA**: automated multimodal frame QA + YouTube Data API upload (video + thumbnail + multi-language `.srt`, default `unlisted`).
