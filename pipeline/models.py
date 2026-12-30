from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field

Mood = Literal[
    "curious",
    "intense",
    "sarcastic",
    "relief",
    "baroque",
    "epic",
    "mystery",
    "somber",
    "triumph",
    "jazz_noir",
]
LayoutType = Literal[
    "single_center",
    "split_compare",
    "whiteboard_list",
    "two_talk",
    "meme_cutaway",
    "chapter_card",
    "narrator_bg",
    "clip_narrator",
    "timeline_strip",
    "newspaper_flash",
    "stat_counter",
    "map_route",
    "dialogue_bubbles",
    "character_dossier",
    "quote_card",
]
TransitionType = Literal["none", "fade_paper", "wipe_left", "zoom_cut"]
KenBurnsType = Literal["zoom_in", "zoom_out", "pan_left", "pan_right", "static"]
AnimationType = Literal["pop_in", "slide_left", "slide_right", "slide_up", "draw_on"]
ElementType = Literal["character", "prop", "symbol", "kinetic_text", "bullet_list"]
TextStyle = Literal["stamp_red", "highlight_yellow", "headline", "stat_big"]
SlotType = Literal[
    "center",
    "left",
    "right",
    "top_banner",
    "bottom_badge",
    "accent_left",
    "accent_right",
    "board",
    "corner_top_right",
    "corner_top_left",
    "hero_left",
    "hero_right",
    "narrator_left",
    "narrator_right",
    "float_prop",
    "callout_card",
]


class Beat(BaseModel):
    id: str
    kind: Literal["narration", "chapter_card"] = "narration"
    narration: str = ""
    pause_after_ms: int = Field(default=0, ge=0, le=5000)
    duration_ms: Optional[int] = Field(default=None, ge=300, le=15000)
    chapter_number: Optional[str] = None
    chapter_title: Optional[str] = None
    chapter_subtitle: Optional[str] = None
    mood: Mood
    visual_hint: str = ""


class ScriptFile(BaseModel):
    video_id: str
    title: str
    language: str = "en-US"
    voice: str = "en-US-AndrewNeural"
    theme: str = "warm_paper"
    beats: list[Beat]


class WordTiming(BaseModel):
    text: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    beat_id: str


class BeatTiming(BaseModel):
    beat_id: str
    kind: Literal["narration", "chapter_card"] = "narration"
    text: str
    mood: Mood
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    speech_end_ms: int = Field(ge=0)
    word_boundary_source: Literal[
        "edge_tts_word_boundary",
        "elevenlabs_char_alignment",
        "proportional_fallback",
        "chapter_card_silence",
    ]


class WordsFile(BaseModel):
    video_id: str
    voice: str
    sample_rate: int = 48000
    total_duration_ms: int = Field(ge=0)
    beats: list[BeatTiming]
    words: list[WordTiming]


class CameraConfig(BaseModel):
    zoom_from: float = 1.0
    zoom_to: float = 1.05
    pan_x: float = 0.0
    pan_y: float = 0.0
    shake_at_ms: Optional[int] = None


class BackgroundConfig(BaseModel):
    kind: Literal["paper", "image", "video"] = "paper"
    asset_id: Optional[str] = None
    file: Optional[str] = None
    dim: float = Field(default=0.25, ge=0.0, le=0.9)
    ken_burns: KenBurnsType = "zoom_in"
    generate_prompt: Optional[str] = None


class TimelineMilestone(BaseModel):
    year: str
    label: str
    sublabel: Optional[str] = None
    highlight: bool = False


class NewspaperConfig(BaseModel):
    paper_name: str = "THE HISTORICAL GAZETTE"
    date_line: str
    headline: str
    subheadline: Optional[str] = None
    body_lines: list[str] = Field(default_factory=list)
    photo_asset_id: Optional[str] = None
    photo_path: Optional[str] = None
    stamp_text: Optional[str] = None


class StatItem(BaseModel):
    label: str
    value: int
    prefix: str = ""
    suffix: str = ""
    subtext: Optional[str] = None
    accent: Literal["red", "blue", "yellow"] = "red"
    asset_id: Optional[str] = None
    asset_path: Optional[str] = None


class MapRouteStop(BaseModel):
    label: str
    sublabel: Optional[str] = None
    x: float = Field(ge=5.0, le=95.0)
    y: float = Field(ge=8.0, le=92.0)
    highlight: bool = False


class MapRouteConfig(BaseModel):
    region_label: Optional[str] = None
    distance_label: Optional[str] = None
    theme_tone: Literal["parchment", "blueprint"] = "parchment"
    stops: list[MapRouteStop] = Field(default_factory=list)


class DialogueLine(BaseModel):
    speaker: Literal["left", "right"]
    speaker_name: Optional[str] = None
    text: str
    tone: Literal["normal", "shout", "whisper", "sarcastic"] = "normal"
    enter_ms: int = Field(default=0, ge=0)
    sfx: Optional[str] = None
    sfx_path: Optional[str] = None


class StoryboardDialogueLine(BaseModel):
    speaker: Literal["left", "right"]
    speaker_name: Optional[str] = None
    text: str
    tone: Literal["normal", "shout", "whisper", "sarcastic"] = "normal"
    cue_word: Optional[str] = None
    offset_ms: Optional[int] = None
    sfx: Optional[str] = None


class DossierFact(BaseModel):
    key: str
    value: str
    highlight: bool = False


class DossierConfig(BaseModel):
    header_tag: str = "HISTORICAL DOSSIER"
    name: str
    role: str
    era: Optional[str] = None
    portrait_asset_id: Optional[str] = None
    portrait_path: Optional[str] = None
    facts: list[DossierFact] = Field(default_factory=list)
    stamp_text: Optional[str] = None
    verdict: Optional[str] = None


class QuoteConfig(BaseModel):
    quote_text: str
    attribution: str
    source_context: Optional[str] = None
    highlight_words: list[str] = Field(default_factory=list)
    portrait_asset_id: Optional[str] = None
    portrait_path: Optional[str] = None
    accent: Literal["red", "blue", "yellow"] = "red"


class ThumbnailConfig(BaseModel):
    badge: str
    title_line1: str
    title_line2: str
    tag: str = "TRUE STORY!"
    left_asset: str
    right_asset: str
    left_accessory: Optional[str] = None
    left_asset_path: Optional[str] = None
    left_accessory_path: Optional[str] = None
    right_asset_path: Optional[str] = None
    background_file: Optional[str] = None
    background_path: Optional[str] = None


class SceneElement(BaseModel):
    id: str
    type: ElementType
    slot: SlotType = "center"
    asset_id: Optional[str] = None
    asset_path: Optional[str] = None
    text: Optional[str] = None
    items: Optional[list[str]] = None
    style: Optional[TextStyle] = None
    label: Optional[str] = None
    scale: float = 1.0
    y_offset: int = 0
    flip_x: bool = False
    accessory: Optional[str] = None
    accessory_path: Optional[str] = None
    enter_ms: int = Field(ge=0)
    animation: AnimationType = "pop_in"
    sfx: Optional[str] = None
    sfx_path: Optional[str] = None
    line_boil: bool = True
    sticker_outline: bool = False
    generate_prompt: Optional[str] = None


class Scene(BaseModel):
    id: str
    beat_id: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    layout: LayoutType
    transition: TransitionType = "none"
    transition_sfx: Optional[str] = None
    transition_sfx_path: Optional[str] = None
    background: BackgroundConfig = Field(default_factory=BackgroundConfig)
    title: Optional[str] = None
    chapter_number: Optional[str] = None
    chapter_subtitle: Optional[str] = None
    left_label: Optional[str] = None
    right_label: Optional[str] = None
    milestones: list[TimelineMilestone] = Field(default_factory=list)
    newspaper: Optional[NewspaperConfig] = None
    stats: list[StatItem] = Field(default_factory=list)
    map_route: Optional[MapRouteConfig] = None
    dialogue: list[DialogueLine] = Field(default_factory=list)
    dossier: Optional[DossierConfig] = None
    quote: Optional[QuoteConfig] = None
    camera: CameraConfig = Field(default_factory=CameraConfig)
    elements: list[SceneElement]


class BgmTrack(BaseModel):
    mood: Mood
    asset_id: str
    file: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)


class AudioConfig(BaseModel):
    voiceover: str
    bgm_tracks: list[BgmTrack]


class TimelineMeta(BaseModel):
    video_id: str
    title: str
    fps: int = 30
    width: int = 1920
    height: int = 1080
    theme: str = "warm_paper"
    total_duration_ms: int = Field(ge=0)
    thumbnail: Optional[ThumbnailConfig] = None


class TimelineFile(BaseModel):
    meta: TimelineMeta
    audio: AudioConfig
    scenes: list[Scene]


class VisualAssetEntry(BaseModel):
    id: str
    category: Literal["character", "prop", "symbol", "accessory", "background", "clip"]
    desc: str
    tags: list[str]
    file: str
    view_box: Optional[str] = "0 0 512 512"
    baseline_y: Optional[int] = None
    duration_ms: Optional[int] = None
    source: str = "library_builtin"


class AudioAssetEntry(BaseModel):
    id: str
    kind: Literal["sfx", "bgm"]
    mood: Optional[str] = None
    tags: list[str]
    duration_ms: int
    file: str
    license: str = "original-synthesized-cc0"
    desc: str = ""


# ---------------------------------------------------------------------------
# Generic Storyboard Schemas (LLM-friendly: cue_word instead of raw ms)
# ---------------------------------------------------------------------------

class StoryboardElement(BaseModel):
    id: str
    type: ElementType
    slot: SlotType = "center"
    asset_id: Optional[str] = None
    text: Optional[str] = None
    items: Optional[list[str]] = None
    style: Optional[TextStyle] = None
    label: Optional[str] = None
    scale: float = 1.0
    y_offset: int = 0
    flip_x: bool = False
    accessory: Optional[str] = None
    cue_word: Optional[str] = None
    offset_ms: int = 0
    animation: AnimationType = "pop_in"
    sfx: Optional[str] = None
    line_boil: bool = True
    sticker_outline: Optional[bool] = None
    generate_prompt: Optional[str] = None


class StoryboardCamera(BaseModel):
    zoom_from: float = 1.0
    zoom_to: float = 1.05
    pan_x: float = 0.0
    pan_y: float = 0.0
    shake_word: Optional[str] = None


class StoryboardScene(BaseModel):
    id: str
    beat_id: str
    layout: LayoutType
    transition: TransitionType = "none"
    transition_sfx: Optional[str] = None
    background: BackgroundConfig = Field(default_factory=BackgroundConfig)
    title: Optional[str] = None
    chapter_number: Optional[str] = None
    chapter_subtitle: Optional[str] = None
    left_label: Optional[str] = None
    right_label: Optional[str] = None
    milestones: list[TimelineMilestone] = Field(default_factory=list)
    newspaper: Optional[NewspaperConfig] = None
    stats: list[StatItem] = Field(default_factory=list)
    map_route: Optional[MapRouteConfig] = None
    dialogue: list[StoryboardDialogueLine] = Field(default_factory=list)
    dossier: Optional[DossierConfig] = None
    quote: Optional[QuoteConfig] = None
    camera: StoryboardCamera = Field(default_factory=StoryboardCamera)
    elements: list[StoryboardElement] = Field(default_factory=list)


class StoryboardFile(BaseModel):
    video_id: str
    title: str
    fps: int = 30
    width: int = 1920
    height: int = 1080
    theme: str = "warm_paper"
    art_direction: Optional[str] = None
    thumbnail: Optional[ThumbnailConfig] = None
    scenes: list[StoryboardScene]
