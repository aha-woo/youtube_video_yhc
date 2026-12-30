from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from models import (
    AudioConfig,
    BackgroundConfig,
    BgmTrack,
    CameraConfig,
    DialogueLine,
    Scene,
    SceneElement,
    ScriptFile,
    StoryboardFile,
    ThumbnailConfig,
    TimelineFile,
    TimelineMeta,
    WordsFile,
)

ROOT = Path(__file__).resolve().parent.parent
VISUAL_CATALOG_PATH = ROOT / "assets" / "catalog" / "assets_catalog.json"
AUDIO_CATALOG_PATH = ROOT / "assets" / "catalog" / "audio_catalog.json"
LEAD_MS = 150


def _load_catalogs() -> tuple[dict[str, dict], dict[str, dict], dict[str, dict]]:
    visual = {
        a["id"]: a
        for a in json.loads(VISUAL_CATALOG_PATH.read_text(encoding="utf-8")).get("assets", [])
    }
    audio_entries = json.loads(AUDIO_CATALOG_PATH.read_text(encoding="utf-8")).get("assets", [])
    sfx = {a["id"]: a for a in audio_entries if a["kind"] == "sfx"}
    bgm_by_mood = {a["mood"]: a for a in audio_entries if a["kind"] == "bgm" and a.get("mood")}
    return visual, sfx, bgm_by_mood


def _find_word_ms(words_doc: WordsFile, beat_id: str, needle: str, fallback_ms: int) -> int:
    target = re.sub(r"[^\w]", "", needle).lower()
    for w in words_doc.words:
        if w.beat_id != beat_id:
            continue
        wnorm = re.sub(r"[^\w]", "", w.text).lower()
        if wnorm == target or (target and target in wnorm):
            return w.start_ms
    return fallback_ms


def _lead(ms: int, floor_ms: int = 0) -> int:
    return max(floor_ms, ms - LEAD_MS)


def _asset_el(
    visual: dict[str, dict],
    sfx_map: dict[str, dict],
    *,
    el_id: str,
    el_type: str,
    slot: str,
    asset_id: str,
    enter_ms: int,
    animation: str = "pop_in",
    sfx: str | None = None,
    scale: float = 1.0,
    flip_x: bool = False,
    label: str | None = None,
    sticker_outline: bool = False,
) -> SceneElement:
    if asset_id not in visual:
        raise ValueError(f"Unknown visual asset_id '{asset_id}' (not in assets_catalog.json).")
    sfx_path = None
    if sfx is not None:
        if sfx not in sfx_map:
            raise ValueError(f"Unknown sfx '{sfx}' (not in audio_catalog.json).")
        sfx_path = sfx_map[sfx]["file"]
    return SceneElement(
        id=el_id,
        type=el_type,  # type: ignore[arg-type]
        slot=slot,  # type: ignore[arg-type]
        asset_id=asset_id,
        asset_path=visual[asset_id]["file"],
        label=label,
        scale=scale,
        flip_x=flip_x,
        enter_ms=enter_ms,
        animation=animation,  # type: ignore[arg-type]
        sfx=sfx,
        sfx_path=sfx_path,
        line_boil=True,
        sticker_outline=sticker_outline,
    )


def _text_el(
    sfx_map: dict[str, dict],
    *,
    el_id: str,
    slot: str,
    text: str,
    style: str,
    enter_ms: int,
    animation: str = "pop_in",
    sfx: str | None = None,
) -> SceneElement:
    sfx_path = None
    if sfx is not None:
        if sfx not in sfx_map:
            raise ValueError(f"Unknown sfx '{sfx}' (not in audio_catalog.json).")
        sfx_path = sfx_map[sfx]["file"]
    return SceneElement(
        id=el_id,
        type="kinetic_text",
        slot=slot,  # type: ignore[arg-type]
        text=text,
        style=style,  # type: ignore[arg-type]
        enter_ms=enter_ms,
        animation=animation,  # type: ignore[arg-type]
        sfx=sfx,
        sfx_path=sfx_path,
        line_boil=False,
    )


def _list_el(
    sfx_map: dict[str, dict],
    *,
    el_id: str,
    slot: str,
    items: list[str],
    enter_ms: int,
    sfx: str | None = "scribble",
) -> SceneElement:
    sfx_path = sfx_map[sfx]["file"] if sfx else None
    return SceneElement(
        id=el_id,
        type="bullet_list",
        slot=slot,  # type: ignore[arg-type]
        items=items,
        enter_ms=enter_ms,
        animation="slide_left",
        sfx=sfx,
        sfx_path=sfx_path,
        line_boil=False,
    )


def _build_bgm_tracks(words_doc: WordsFile, bgm_by_mood: dict[str, dict]) -> list[BgmTrack]:
    tracks: list[BgmTrack] = []
    for idx, bt in enumerate(words_doc.beats):
        mood = bt.mood
        if mood not in bgm_by_mood:
            raise ValueError(f"No BGM registered for mood '{mood}' in audio_catalog.json.")
        end_ms = words_doc.total_duration_ms if idx == len(words_doc.beats) - 1 else bt.end_ms
        if tracks and tracks[-1].mood == mood:
            tracks[-1].end_ms = end_ms
        else:
            entry = bgm_by_mood[mood]
            tracks.append(
                BgmTrack(
                    mood=mood,
                    asset_id=entry["id"],
                    file=entry["file"],
                    start_ms=bt.start_ms,
                    end_ms=end_ms,
                )
            )
    return tracks


# ---------------------------------------------------------------------------
# V2 Generic Storyboard-Driven Compiler (zero hardcoded episode content)
# ---------------------------------------------------------------------------

def compile_from_storyboard(project_dir: Path) -> TimelineFile:
    script = ScriptFile.model_validate_json((project_dir / "script.json").read_text(encoding="utf-8"))
    words_doc = WordsFile.model_validate_json((project_dir / "words.json").read_text(encoding="utf-8"))
    sb = StoryboardFile.model_validate_json((project_dir / "storyboard.json").read_text(encoding="utf-8"))
    visual, sfx_map, bgm_by_mood = _load_catalogs()

    bmap = {b.beat_id: b for b in words_doc.beats}
    smap = {b.id: b for b in script.beats}
    total_ms = words_doc.total_duration_ms

    # Compute scene start/end boundaries:
    # - First scene starts at 0
    # - Chapter cards snap cleanly to beat.start_ms so they never cut off prior speech
    # - Narrative scenes get -150ms anticipation lead
    starts: list[int] = []
    for i, sc_sb in enumerate(sb.scenes):
        if sc_sb.beat_id not in bmap:
            raise ValueError(f"Storyboard scene '{sc_sb.id}' references unknown beat_id '{sc_sb.beat_id}'.")
        bt = bmap[sc_sb.beat_id]
        if i == 0:
            starts.append(0)
        elif sc_sb.layout == "chapter_card" or bt.kind == "chapter_card":
            starts.append(bt.start_ms)
        else:
            starts.append(_lead(bt.start_ms, starts[-1]))

    scenes: list[Scene] = []
    for i, sc_sb in enumerate(sb.scenes):
        sc_start = starts[i]
        sc_end = total_ms if i == len(sb.scenes) - 1 else max(sc_start + 300, starts[i + 1])
        beat_script = smap[sc_sb.beat_id]

        # Validate & resolve background
        bg = BackgroundConfig.model_validate(sc_sb.background.model_dump())
        if bg.kind in ("image", "video"):
            if bg.asset_id:
                if bg.asset_id not in visual:
                    raise ValueError(
                        f"Scene '{sc_sb.id}' references unknown background asset_id '{bg.asset_id}'."
                    )
                bg.file = visual[bg.asset_id]["file"]
            elif not bg.file:
                raise ValueError(f"Scene '{sc_sb.id}' background kind='{bg.kind}' requires asset_id or file.")

        is_rich_bg = bg.kind in ("image", "video")

        # Validate transition SFX
        tr_sfx_path = None
        if sc_sb.transition_sfx:
            if sc_sb.transition_sfx not in sfx_map:
                raise ValueError(f"Unknown transition_sfx '{sc_sb.transition_sfx}' in scene '{sc_sb.id}'.")
            tr_sfx_path = sfx_map[sc_sb.transition_sfx]["file"]

        # Resolve camera shake word
        shake_ms = None
        if sc_sb.camera.shake_word:
            shake_ms = _lead(
                _find_word_ms(words_doc, sc_sb.beat_id, sc_sb.camera.shake_word, sc_start + 800),
                sc_start,
            )

        # Resolve elements
        compiled_els: list[SceneElement] = []
        for el in sc_sb.elements:
            if el.cue_word:
                enter_ms = _lead(
                    _find_word_ms(words_doc, sc_sb.beat_id, el.cue_word, sc_start + el.offset_ms),
                    sc_start,
                )
            else:
                enter_ms = min(sc_end - 100, max(sc_start, sc_start + el.offset_ms))

            asset_path = None
            if el.asset_id:
                if el.asset_id not in visual:
                    raise ValueError(
                        f"Scene '{sc_sb.id}' element '{el.id}' references unknown asset_id '{el.asset_id}'."
                    )
                asset_path = visual[el.asset_id]["file"]

            sfx_path = None
            if el.sfx:
                if el.sfx not in sfx_map:
                    raise ValueError(f"Unknown sfx '{el.sfx}' in scene '{sc_sb.id}' element '{el.id}'.")
                sfx_path = sfx_map[el.sfx]["file"]

            accessory_path = None
            if el.accessory:
                if el.accessory not in visual:
                    raise ValueError(
                        f"Scene '{sc_sb.id}' element '{el.id}' references unknown accessory '{el.accessory}'."
                    )
                accessory_path = visual[el.accessory]["file"]

            auto_outline = (
                el.sticker_outline
                if el.sticker_outline is not None
                else (is_rich_bg and el.type in ("character", "prop", "symbol"))
            )

            compiled_els.append(
                SceneElement(
                    id=el.id,
                    type=el.type,
                    slot=el.slot,
                    asset_id=el.asset_id,
                    asset_path=asset_path,
                    text=el.text,
                    items=el.items,
                    style=el.style,
                    label=el.label,
                    scale=el.scale,
                    y_offset=el.y_offset,
                    flip_x=el.flip_x,
                    accessory=el.accessory,
                    accessory_path=accessory_path,
                    enter_ms=enter_ms,
                    animation=el.animation,
                    sfx=el.sfx,
                    sfx_path=sfx_path,
                    line_boil=el.line_boil,
                    sticker_outline=auto_outline,
                    generate_prompt=el.generate_prompt,
                )
            )

        # Validate & resolve newspaper photo asset
        newspaper_out = None
        if sc_sb.newspaper:
            newspaper_out = sc_sb.newspaper.model_copy(deep=True)
            if newspaper_out.photo_asset_id:
                if newspaper_out.photo_asset_id not in visual:
                    raise ValueError(
                        f"Scene '{sc_sb.id}' newspaper references unknown photo_asset_id '{newspaper_out.photo_asset_id}'."
                    )
                newspaper_out.photo_path = visual[newspaper_out.photo_asset_id]["file"]

        # Validate & resolve stat counter icons
        stats_out = []
        for st in sc_sb.stats:
            st_copy = st.model_copy(deep=True)
            if st_copy.asset_id:
                if st_copy.asset_id not in visual:
                    raise ValueError(
                        f"Scene '{sc_sb.id}' stat '{st_copy.label}' references unknown asset_id '{st_copy.asset_id}'."
                    )
                st_copy.asset_path = visual[st_copy.asset_id]["file"]
            stats_out.append(st_copy)

        # Resolve map_route config
        map_route_out = sc_sb.map_route.model_copy(deep=True) if sc_sb.map_route else None

        # Compile & validate dialogue bubbles
        dialogue_out: list[DialogueLine] = []
        if sc_sb.dialogue:
            scene_span = max(600, sc_end - sc_start)
            auto_step = max(450, int(scene_span / max(1, len(sc_sb.dialogue) + 0.4)))
            for d_idx, dl in enumerate(sc_sb.dialogue):
                if dl.cue_word:
                    d_enter = _lead(
                        _find_word_ms(words_doc, sc_sb.beat_id, dl.cue_word, sc_start + d_idx * auto_step),
                        sc_start,
                    )
                elif dl.offset_ms is not None:
                    d_enter = min(sc_end - 120, max(sc_start, sc_start + dl.offset_ms))
                else:
                    d_enter = min(sc_end - 120, sc_start + 120 + d_idx * auto_step)

                d_sfx_path = None
                if dl.sfx:
                    if dl.sfx not in sfx_map:
                        raise ValueError(
                            f"Unknown dialogue sfx '{dl.sfx}' in scene '{sc_sb.id}' line {d_idx}."
                        )
                    d_sfx_path = sfx_map[dl.sfx]["file"]

                dialogue_out.append(
                    DialogueLine(
                        speaker=dl.speaker,
                        speaker_name=dl.speaker_name,
                        text=dl.text,
                        tone=dl.tone,
                        enter_ms=d_enter,
                        sfx=dl.sfx,
                        sfx_path=d_sfx_path,
                    )
                )

        # Validate & resolve character dossier portrait
        dossier_out = None
        if sc_sb.dossier:
            dossier_out = sc_sb.dossier.model_copy(deep=True)
            if dossier_out.portrait_asset_id:
                if dossier_out.portrait_asset_id not in visual:
                    raise ValueError(
                        f"Scene '{sc_sb.id}' dossier references unknown portrait_asset_id '{dossier_out.portrait_asset_id}'."
                    )
                dossier_out.portrait_path = visual[dossier_out.portrait_asset_id]["file"]

        # Validate & resolve quote card portrait
        quote_out = None
        if sc_sb.quote:
            quote_out = sc_sb.quote.model_copy(deep=True)
            if quote_out.portrait_asset_id:
                if quote_out.portrait_asset_id not in visual:
                    raise ValueError(
                        f"Scene '{sc_sb.id}' quote references unknown portrait_asset_id '{quote_out.portrait_asset_id}'."
                    )
                quote_out.portrait_path = visual[quote_out.portrait_asset_id]["file"]

        scenes.append(
            Scene(
                id=sc_sb.id,
                beat_id=sc_sb.beat_id,
                start_ms=sc_start,
                end_ms=sc_end,
                layout=sc_sb.layout,
                transition=sc_sb.transition,
                transition_sfx=sc_sb.transition_sfx,
                transition_sfx_path=tr_sfx_path,
                background=bg,
                title=sc_sb.title or beat_script.chapter_title,
                chapter_number=sc_sb.chapter_number or beat_script.chapter_number,
                chapter_subtitle=sc_sb.chapter_subtitle or beat_script.chapter_subtitle,
                left_label=sc_sb.left_label,
                right_label=sc_sb.right_label,
                milestones=list(sc_sb.milestones),
                newspaper=newspaper_out,
                stats=stats_out,
                map_route=map_route_out,
                dialogue=dialogue_out,
                dossier=dossier_out,
                quote=quote_out,
                camera=CameraConfig(
                    zoom_from=sc_sb.camera.zoom_from,
                    zoom_to=sc_sb.camera.zoom_to,
                    pan_x=sc_sb.camera.pan_x,
                    pan_y=sc_sb.camera.pan_y,
                    shake_at_ms=shake_ms,
                ),
                elements=compiled_els,
            )
        )

    # Resolve thumbnail metadata
    thumb_cfg: ThumbnailConfig | None = None
    if sb.thumbnail:
        th = ThumbnailConfig.model_validate(sb.thumbnail.model_dump())
        if th.left_asset not in visual:
            raise ValueError(f"Unknown thumbnail left_asset '{th.left_asset}'.")
        if th.right_asset not in visual:
            raise ValueError(f"Unknown thumbnail right_asset '{th.right_asset}'.")
        th.left_asset_path = visual[th.left_asset]["file"]
        th.right_asset_path = visual[th.right_asset]["file"]
        if th.left_accessory:
            if th.left_accessory not in visual:
                raise ValueError(f"Unknown thumbnail left_accessory '{th.left_accessory}'.")
            th.left_accessory_path = visual[th.left_accessory]["file"]
        if th.background_file:
            if th.background_file not in visual:
                raise ValueError(f"Unknown thumbnail background_file '{th.background_file}'.")
            th.background_path = visual[th.background_file]["file"]
        thumb_cfg = th

    timeline = TimelineFile(
        meta=TimelineMeta(
            video_id=script.video_id,
            title=sb.title or script.title,
            fps=sb.fps,
            width=sb.width,
            height=sb.height,
            theme=sb.theme or script.theme,
            total_duration_ms=total_ms,
            thumbnail=thumb_cfg,
        ),
        audio=AudioConfig(
            voiceover="voice.wav",
            bgm_tracks=_build_bgm_tracks(words_doc, bgm_by_mood),
        ),
        scenes=scenes,
    )
    out_path = project_dir / "timeline.json"
    out_path.write_text(timeline.model_dump_json(indent=2), encoding="utf-8")
    print(
        f"Timeline compiled (generic storyboard): {out_path} | scenes={len(scenes)} | "
        f"bgm_tracks={len(timeline.audio.bgm_tracks)} | duration={total_ms}ms"
    )
    return timeline


# ---------------------------------------------------------------------------
# V1 Legacy Builder (kept for backward compatibility with 20261229_emu_war)
# ---------------------------------------------------------------------------

def build_emu_war_timeline(project_dir: Path) -> TimelineFile:
    script = ScriptFile.model_validate_json((project_dir / "script.json").read_text(encoding="utf-8"))
    words_doc = WordsFile.model_validate_json((project_dir / "words.json").read_text(encoding="utf-8"))
    visual, sfx_map, bgm_by_mood = _load_catalogs()

    bmap = {b.beat_id: b for b in words_doc.beats}
    total_ms = words_doc.total_duration_ms

    b1, b2, b3, b4, b5, b6 = [bmap[f"beat_0{i}"] for i in range(1, 7)]
    s1_start, s1_end = 0, _lead(b2.start_ms)
    s2_start, s2_end = s1_end, _lead(b3.start_ms)
    s3_start, s3_end = s2_end, _lead(b4.start_ms)
    s4_start, s4_end = s3_end, _lead(b5.start_ms)
    s5_start, s5_end = s4_end, _lead(b6.start_ms)
    s6_start, s6_end = s5_end, total_ms

    t_war = _lead(_find_word_ms(words_doc, "beat_01", "war", b1.start_ms + 1800), s1_start)
    t_twenty = _lead(_find_word_ms(words_doc, "beat_01", "twenty", b1.start_ms + 2600), s1_start)
    t_emus2 = _lead(_find_word_ms(words_doc, "beat_02", "emus", b2.start_ms + 1400), s2_start)
    t_wheat = _lead(_find_word_ms(words_doc, "beat_02", "wheat", b2.start_ms + 2200), s2_start)
    t_soldiers = _lead(_find_word_ms(words_doc, "beat_03", "soldiers", b3.start_ms + 1200), s3_start)
    t_machine = _lead(_find_word_ms(words_doc, "beat_03", "machine", b3.start_ms + 2100), s3_start)
    t_ammo = _lead(_find_word_ms(words_doc, "beat_03", "thousand", b3.start_ms + 3000), s3_start)
    t_wrong = _lead(_find_word_ms(words_doc, "beat_04", "wrong", b4.start_ms + 1200), s4_start)
    t_squads = _lead(_find_word_ms(words_doc, "beat_04", "squads", b4.start_ms + 2300), s4_start)
    t_thirty = _lead(_find_word_ms(words_doc, "beat_04", "thirty", b4.start_ms + 3200), s4_start)
    t_fired = _lead(_find_word_ms(words_doc, "beat_05", "fired", b5.start_ms + 1600), s5_start)
    t_barely = _lead(_find_word_ms(words_doc, "beat_05", "barely", b5.start_ms + 3000), s5_start)
    t_mocked = _lead(_find_word_ms(words_doc, "beat_06", "mocked", b6.start_ms + 1500), s6_start)
    t_undefeated = _lead(_find_word_ms(words_doc, "beat_06", "undefeated", b6.start_ms + 3200), s6_start)

    scenes = [
        Scene(
            id="scene_01", beat_id="beat_01", start_ms=s1_start, end_ms=s1_end,
            layout="single_center", title="WESTERN AUSTRALIA · 1932",
            camera=CameraConfig(zoom_from=1.0, zoom_to=1.07, shake_at_ms=t_twenty),
            elements=[
                _asset_el(visual, sfx_map, el_id="s1_soldier", el_type="character", slot="hero_left", asset_id="stick_confused", enter_ms=s1_start, animation="pop_in", sfx="pop", scale=1.08, label="THE ARMY"),
                _asset_el(visual, sfx_map, el_id="s1_emu", el_type="prop", slot="hero_right", asset_id="prop_emu", enter_ms=t_war, animation="slide_right", sfx="whoosh", scale=1.08, flip_x=True, label="20,000 BIRDS"),
                _text_el(sfx_map, el_id="s1_stamp", slot="top_banner", text="1932: WAR VS BIRDS", style="stamp_red", enter_ms=t_twenty, animation="pop_in", sfx="thud"),
            ],
        ),
        Scene(
            id="scene_02", beat_id="beat_02", start_ms=s2_start, end_ms=s2_end,
            layout="split_compare", title="THE CRISIS", left_label="DESPERATE FARMERS", right_label="20,000 EMUS",
            camera=CameraConfig(zoom_from=1.0, zoom_to=1.04),
            elements=[
                _asset_el(visual, sfx_map, el_id="s2_farmer", el_type="character", slot="left", asset_id="stick_panic", enter_ms=s2_start, animation="slide_left", sfx="whoosh", scale=1.04),
                _asset_el(visual, sfx_map, el_id="s2_wheat", el_type="prop", slot="right", asset_id="prop_wheat", enter_ms=t_emus2, animation="draw_on", sfx="scribble", scale=0.95),
                _asset_el(visual, sfx_map, el_id="s2_emu", el_type="prop", slot="accent_right", asset_id="prop_emu", enter_ms=t_wheat, animation="slide_right", sfx="pop", scale=0.85, flip_x=True),
                _text_el(sfx_map, el_id="s2_badge", slot="bottom_badge", text="WHEAT FIELDS TRAMPLED", style="highlight_yellow", enter_ms=t_wheat, animation="pop_in", sfx="ding"),
            ],
        ),
        Scene(
            id="scene_03", beat_id="beat_03", start_ms=s3_start, end_ms=s3_end,
            layout="whiteboard_list", title="THE BATTLE PLAN",
            camera=CameraConfig(zoom_from=1.0, zoom_to=1.05),
            elements=[
                _asset_el(visual, sfx_map, el_id="s3_point", el_type="character", slot="left", asset_id="stick_point", enter_ms=s3_start, animation="pop_in", sfx="whoosh", scale=1.05),
                _asset_el(visual, sfx_map, el_id="s3_map", el_type="prop", slot="corner_top_right", asset_id="prop_map_au", enter_ms=t_soldiers, animation="draw_on", sfx="scribble", scale=0.88),
                _list_el(sfx_map, el_id="s3_list", slot="board", items=["Real Soldiers", "2 Lewis Machine Guns", "10,000 Rounds of Ammo"], enter_ms=t_soldiers, sfx="pop"),
                _asset_el(visual, sfx_map, el_id="s3_gun", el_type="prop", slot="right", asset_id="prop_machinegun", enter_ms=t_machine, animation="slide_up", sfx="thud", scale=0.95),
                _text_el(sfx_map, el_id="s3_ammo_badge", slot="bottom_badge", text="10,000 ROUNDS LOADED", style="highlight_yellow", enter_ms=t_ammo, animation="pop_in", sfx="ding"),
            ],
        ),
        Scene(
            id="scene_04", beat_id="beat_04", start_ms=s4_start, end_ms=s4_end,
            layout="two_talk", title="EXPECTATION VS REALITY",
            camera=CameraConfig(zoom_from=1.0, zoom_to=1.06, shake_at_ms=t_wrong),
            elements=[
                _asset_el(visual, sfx_map, el_id="s4_shrug", el_type="character", slot="left", asset_id="stick_shrug", enter_ms=s4_start, animation="pop_in", sfx="pop", scale=1.06, label="EASY WIN?"),
                _asset_el(visual, sfx_map, el_id="s4_emu", el_type="prop", slot="right", asset_id="prop_emu", enter_ms=t_squads, animation="slide_right", sfx="whoosh", scale=1.10, label="TINY SQUADS"),
                _asset_el(visual, sfx_map, el_id="s4_cross", el_type="symbol", slot="center", asset_id="symbol_cross", enter_ms=t_wrong, animation="pop_in", sfx="error", scale=0.72),
                _text_el(sfx_map, el_id="s4_wrong", slot="top_banner", text="WRONG!", style="stamp_red", enter_ms=t_wrong, animation="pop_in", sfx="thud"),
                _text_el(sfx_map, el_id="s4_speed", slot="bottom_badge", text="OUTRAN BULLETS · 30 MPH", style="highlight_yellow", enter_ms=t_thirty, animation="slide_up", sfx="ding"),
            ],
        ),
        Scene(
            id="scene_05", beat_id="beat_05", start_ms=s5_start, end_ms=s5_end,
            layout="split_compare", title="ONE MONTH LATER", left_label="AMMO FIRED", right_label="THE DAMAGE",
            camera=CameraConfig(zoom_from=1.0, zoom_to=1.05, shake_at_ms=t_fired),
            elements=[
                _asset_el(visual, sfx_map, el_id="s5_gun", el_type="prop", slot="left", asset_id="prop_machinegun", enter_ms=s5_start, animation="slide_left", sfx="whoosh", scale=1.02),
                _text_el(sfx_map, el_id="s5_stat", slot="accent_left", text="~10,000 ROUNDS", style="stat_big", enter_ms=t_fired, animation="pop_in", sfx="thud"),
                _asset_el(visual, sfx_map, el_id="s5_shocked", el_type="character", slot="right", asset_id="stick_shocked", enter_ms=t_fired, animation="pop_in", sfx="error", scale=0.98),
                _asset_el(visual, sfx_map, el_id="s5_emu", el_type="prop", slot="accent_right", asset_id="prop_emu", enter_ms=s5_start + 350, animation="pop_in", sfx="pop", scale=0.78, flip_x=True),
                _text_el(sfx_map, el_id="s5_badge", slot="bottom_badge", text="BARELY A DENT", style="highlight_yellow", enter_ms=t_barely, animation="pop_in", sfx="ding"),
            ],
        ),
        Scene(
            id="scene_06", beat_id="beat_06", start_ms=s6_start, end_ms=s6_end,
            layout="meme_cutaway", title="OFFICIAL RESULT",
            camera=CameraConfig(zoom_from=1.0, zoom_to=1.08),
            elements=[
                _asset_el(visual, sfx_map, el_id="s6_emu", el_type="prop", slot="hero_left", asset_id="prop_emu", enter_ms=s6_start, animation="pop_in", sfx="whoosh", scale=1.06),
                _asset_el(visual, sfx_map, el_id="s6_trophy", el_type="symbol", slot="center", asset_id="symbol_trophy", enter_ms=t_mocked, animation="pop_in", sfx="ding", scale=0.96),
                _asset_el(visual, sfx_map, el_id="s6_smug", el_type="character", slot="hero_right", asset_id="stick_smug", enter_ms=t_mocked, animation="slide_right", sfx="pop", scale=1.06),
                _text_el(sfx_map, el_id="s6_score", slot="top_banner", text="EMUS: 1   ARMY: 0", style="stamp_red", enter_ms=t_undefeated, animation="pop_in", sfx="thud"),
                _text_el(sfx_map, el_id="s6_badge", slot="bottom_badge", text="UNDEFEATED SINCE 1932", style="highlight_yellow", enter_ms=t_undefeated, animation="slide_up", sfx="ding"),
            ],
        ),
    ]

    timeline = TimelineFile(
        meta=TimelineMeta(
            video_id=script.video_id,
            title=script.title,
            fps=30,
            width=1920,
            height=1080,
            theme=script.theme,
            total_duration_ms=total_ms,
        ),
        audio=AudioConfig(
            voiceover="voice.wav",
            bgm_tracks=_build_bgm_tracks(words_doc, bgm_by_mood),
        ),
        scenes=scenes,
    )
    out_path = project_dir / "timeline.json"
    out_path.write_text(timeline.model_dump_json(indent=2), encoding="utf-8")
    print(
        f"Timeline compiled (V1 legacy): {out_path} | scenes={len(scenes)} | "
        f"bgm_tracks={len(timeline.audio.bgm_tracks)} | duration={total_ms}ms"
    )
    return timeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile validated timeline.json from script + words + storyboard + catalogs.")
    parser.add_argument("--project", required=True, help="Project ID under projects/")
    args = parser.parse_args()

    project_dir = ROOT / "projects" / args.project
    if (project_dir / "storyboard.json").exists():
        compile_from_storyboard(project_dir)
    elif args.project == "20261229_emu_war":
        build_emu_war_timeline(project_dir)
    else:
        raise FileNotFoundError(
            f"Missing storyboard.json in {project_dir}. V2 projects require storyboard.json."
        )


if __name__ == "__main__":
    main()
