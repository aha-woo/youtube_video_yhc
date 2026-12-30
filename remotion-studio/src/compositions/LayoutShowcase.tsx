import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { PaperCanvas } from "../components/PaperCanvas";
import { LineBoilFilter } from "../components/LineBoilFilter";
import { SceneRenderer } from "../components/layouts/SceneRenderer";
import { Scene } from "../types";

const SHOWCASE_SCENES: Scene[] = [
  {
    id: "show_timeline",
    beat_id: "b1",
    start_ms: 0,
    end_ms: 2000,
    layout: "timeline_strip",
    transition: "none",
    title: "RISE & FALL OF NAPOLEON",
    background: { kind: "paper" },
    camera: { zoom_from: 1.0, zoom_to: 1.0 },
    milestones: [
      { year: "1804", label: "Emperor", sublabel: "Crowned in Paris" },
      { year: "1807", label: "Tilsit & Bunnies", sublabel: "Peak of power (almost)", highlight: true },
      { year: "1812", label: "Russia", sublabel: "Costly winter retreat" },
      { year: "1815", label: "Waterloo", sublabel: "Final defeat" },
    ],
    elements: [
      {
        id: "st_nap",
        type: "character",
        slot: "narrator_left",
        asset_id: "stick_napoleon",
        asset_path: "assets/svg/characters/stick_napoleon.svg",
        enter_ms: 0,
        animation: "pop_in",
        line_boil: true,
        sticker_outline: false,
      },
    ],
  },
  {
    id: "show_newspaper",
    beat_id: "b2",
    start_ms: 2000,
    end_ms: 4000,
    layout: "newspaper_flash",
    transition: "none",
    title: "PRESS REACTION",
    background: { kind: "paper" },
    camera: { zoom_from: 1.0, zoom_to: 1.0 },
    newspaper: {
      paper_name: "THE PARIS GAZETTE",
      date_line: "JULY 1807 · SPECIAL EDITION",
      headline: "EMPEROR ROUTED BY 3,000 RABBITS!",
      subheadline: "Imperial hunting party overwhelmed on French estate",
      body_lines: [
        "Witnesses report that moments after wooden crates swung open, thousands of starving farm-raised bunnies formed a relentless furry wave straight toward Napoleon.",
        "Chief of staff Alexandre Berthier declined to comment on why domestic rabbits were purchased instead of wild hares.",
        "By dusk, the Emperor had retreated into his carriage while generals desperately waved riding crops.",
      ],
      photo_path: "assets/backgrounds/bg_carriage_retreat.png",
      stamp_text: "EXTRA!",
    },
    elements: [],
  },
  {
    id: "show_stats",
    beat_id: "b3",
    start_ms: 4000,
    end_ms: 6000,
    layout: "stat_counter",
    transition: "none",
    title: "THE NUMBERS",
    background: { kind: "paper" },
    camera: { zoom_from: 1.0, zoom_to: 1.0 },
    stats: [
      {
        label: "HUNGRY BUNNIES",
        value: 3000,
        suffix: "+",
        subtext: "Starving for dinner",
        accent: "red",
        asset_path: "assets/svg/props/prop_bunny.svg",
      },
      {
        label: "EMPEROR OF FRANCE",
        value: 1,
        subtext: "Outnumbered & outflanked",
        accent: "blue",
        asset_path: "assets/svg/characters/stick_napoleon.svg",
      },
    ],
    elements: [
      {
        id: "st_badge",
        type: "kinetic_text",
        slot: "bottom_badge",
        text: "TOTAL FLUFFY VICTORY",
        style: "highlight_yellow",
        enter_ms: 4400,
        animation: "pop_in",
        line_boil: false,
      },
    ],
  },
  {
    id: "show_bicorne",
    beat_id: "b4",
    start_ms: 6000,
    end_ms: 8000,
    layout: "narrator_bg",
    transition: "none",
    title: "CLEAN STICKER OUTLINE CHECK",
    background: {
      kind: "image",
      file: "assets/backgrounds/bg_french_estate_meadow.png",
      dim: 0.28,
      ken_burns: "static",
    },
    camera: { zoom_from: 1.0, zoom_to: 1.0 },
    elements: [
      {
        id: "sb_nap",
        type: "character",
        slot: "narrator_left",
        asset_id: "stick_napoleon",
        asset_path: "assets/svg/characters/stick_napoleon.svg",
        enter_ms: 6000,
        animation: "pop_in",
        scale: 1.02,
        line_boil: true,
        sticker_outline: true,
      },
      {
        id: "sb_hat",
        type: "prop",
        slot: "float_prop",
        asset_id: "prop_bicorne",
        asset_path: "assets/svg/props/prop_bicorne.svg",
        enter_ms: 6000,
        animation: "pop_in",
        scale: 0.94,
        line_boil: true,
        sticker_outline: true,
      },
      {
        id: "sb_badge",
        type: "kinetic_text",
        slot: "bottom_badge",
        text: "NO SHADOW SAUCER UNDER FLOATING HAT",
        style: "highlight_yellow",
        enter_ms: 6200,
        animation: "pop_in",
        line_boil: false,
      },
    ],
  },
];

export const LayoutShowcase: React.FC = () => {
  return (
    <PaperCanvas>
      <LineBoilFilter id="line-boil" scale={2.6} />
      {SHOWCASE_SCENES.map((sc, i) => (
        <Sequence key={sc.id} from={i * 60} durationInFrames={60}>
          <AbsoluteFill>
            <SceneRenderer scene={sc} durationFrames={60} />
          </AbsoluteFill>
        </Sequence>
      ))}
    </PaperCanvas>
  );
};
