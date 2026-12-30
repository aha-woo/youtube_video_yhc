export type Mood =
  | "curious"
  | "intense"
  | "sarcastic"
  | "relief"
  | "baroque"
  | "epic"
  | "mystery"
  | "somber"
  | "triumph"
  | "jazz_noir";

export type LayoutType =
  | "single_center"
  | "split_compare"
  | "whiteboard_list"
  | "two_talk"
  | "meme_cutaway"
  | "chapter_card"
  | "narrator_bg"
  | "clip_narrator"
  | "timeline_strip"
  | "newspaper_flash"
  | "stat_counter"
  | "map_route"
  | "dialogue_bubbles"
  | "character_dossier"
  | "quote_card";

export type TransitionType = "none" | "fade_paper" | "wipe_left" | "zoom_cut";
export type KenBurnsType = "zoom_in" | "zoom_out" | "pan_left" | "pan_right" | "static";

export type AnimationType =
  | "pop_in"
  | "slide_left"
  | "slide_right"
  | "slide_up"
  | "draw_on";

export type ElementType =
  | "character"
  | "prop"
  | "symbol"
  | "kinetic_text"
  | "bullet_list";

export type TextStyle =
  | "stamp_red"
  | "highlight_yellow"
  | "headline"
  | "stat_big";

export type SlotType =
  | "center"
  | "left"
  | "right"
  | "top_banner"
  | "bottom_badge"
  | "accent_left"
  | "accent_right"
  | "board"
  | "corner_top_right"
  | "corner_top_left"
  | "hero_left"
  | "hero_right"
  | "narrator_left"
  | "narrator_right"
  | "float_prop"
  | "callout_card";

export interface CameraConfig {
  zoom_from: number;
  zoom_to: number;
  pan_x?: number;
  pan_y?: number;
  shake_at_ms?: number | null;
}

export interface BackgroundConfig {
  kind: "paper" | "image" | "video";
  asset_id?: string | null;
  file?: string | null;
  dim?: number;
  ken_burns?: KenBurnsType;
}

export interface ThumbnailConfig {
  badge: string;
  title_line1: string;
  title_line2: string;
  tag: string;
  left_asset: string;
  right_asset: string;
  left_accessory?: string | null;
  left_asset_path?: string | null;
  left_accessory_path?: string | null;
  right_asset_path?: string | null;
  background_file?: string | null;
  background_path?: string | null;
}

export interface SceneElement {
  id: string;
  type: ElementType;
  slot: SlotType;
  asset_id?: string | null;
  asset_path?: string | null;
  text?: string | null;
  items?: string[] | null;
  style?: TextStyle | null;
  label?: string | null;
  scale?: number;
  y_offset?: number;
  flip_x?: boolean;
  accessory?: string | null;
  accessory_path?: string | null;
  enter_ms: number;
  animation: AnimationType;
  sfx?: string | null;
  sfx_path?: string | null;
  line_boil?: boolean;
  sticker_outline?: boolean;
  generate_prompt?: string | null;
}

export interface TimelineMilestone {
  year: string;
  label: string;
  sublabel?: string | null;
  highlight?: boolean;
}

export interface NewspaperConfig {
  paper_name?: string;
  date_line: string;
  headline: string;
  subheadline?: string | null;
  body_lines?: string[];
  photo_asset_id?: string | null;
  photo_path?: string | null;
  stamp_text?: string | null;
}

export interface StatItem {
  label: string;
  value: number;
  prefix?: string;
  suffix?: string;
  subtext?: string | null;
  accent?: "red" | "blue" | "yellow";
  asset_id?: string | null;
  asset_path?: string | null;
}

export interface MapRouteStop {
  label: string;
  sublabel?: string | null;
  x: number;
  y: number;
  highlight?: boolean;
}

export interface MapRouteConfig {
  region_label?: string | null;
  distance_label?: string | null;
  theme_tone?: "parchment" | "blueprint";
  stops: MapRouteStop[];
}

export interface DialogueLine {
  speaker: "left" | "right";
  speaker_name?: string | null;
  text: string;
  tone?: "normal" | "shout" | "whisper" | "sarcastic";
  enter_ms: number;
  sfx?: string | null;
  sfx_path?: string | null;
}

export interface DossierFact {
  key: string;
  value: string;
  highlight?: boolean;
}

export interface DossierConfig {
  header_tag?: string;
  name: string;
  role: string;
  era?: string | null;
  portrait_asset_id?: string | null;
  portrait_path?: string | null;
  facts: DossierFact[];
  stamp_text?: string | null;
  verdict?: string | null;
}

export interface QuoteConfig {
  quote_text: string;
  attribution: string;
  source_context?: string | null;
  highlight_words?: string[];
  portrait_asset_id?: string | null;
  portrait_path?: string | null;
  accent?: "red" | "blue" | "yellow";
}

export interface Scene {
  id: string;
  beat_id: string;
  start_ms: number;
  end_ms: number;
  layout: LayoutType;
  transition?: TransitionType;
  transition_sfx?: string | null;
  transition_sfx_path?: string | null;
  background?: BackgroundConfig;
  title?: string | null;
  chapter_number?: string | null;
  chapter_subtitle?: string | null;
  left_label?: string | null;
  right_label?: string | null;
  milestones?: TimelineMilestone[];
  newspaper?: NewspaperConfig | null;
  stats?: StatItem[];
  map_route?: MapRouteConfig | null;
  dialogue?: DialogueLine[];
  dossier?: DossierConfig | null;
  quote?: QuoteConfig | null;
  camera: CameraConfig;
  elements: SceneElement[];
}

export interface BgmTrack {
  mood: Mood;
  asset_id: string;
  file: string;
  start_ms: number;
  end_ms: number;
}

export interface TimelineMeta {
  video_id: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  theme: string;
  total_duration_ms: number;
  thumbnail?: ThumbnailConfig | null;
}

export interface TimelineFile {
  meta: TimelineMeta;
  audio: {
    voiceover: string;
    bgm_tracks: BgmTrack[];
  };
  scenes: Scene[];
}

export interface WordTiming {
  text: string;
  start_ms: number;
  end_ms: number;
  beat_id: string;
}

export interface BeatTiming {
  beat_id: string;
  kind?: "narration" | "chapter_card";
  text: string;
  mood: Mood;
  start_ms: number;
  end_ms: number;
  speech_end_ms: number;
  word_boundary_source: string;
}

export interface WordsFile {
  video_id: string;
  voice: string;
  sample_rate: number;
  total_duration_ms: number;
  beats: BeatTiming[];
  words: WordTiming[];
}

export type StickVideoProps = {
  includeBgmInRender?: boolean;
  showSubtitles?: boolean;
  timeline?: TimelineFile;
  wordsData?: WordsFile;
};
