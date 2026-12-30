import React from "react";
import {
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Scene, SceneElement } from "../../types";
import { THEME, msToFrame } from "../../theme";
import { BackgroundLayer } from "../BackgroundLayer";
import { TransitionWrapper } from "../TransitionWrapper";
import { CameraRig } from "../CameraRig";
import { AnimatedAsset } from "../AnimatedAsset";
import { KineticText } from "../KineticText";
import {
  CharacterDossierLayout,
  DialogueBubblesLayout,
  MapRouteLayout,
  NewspaperFlashLayout,
  QuoteCardLayout,
  StatCounterLayout,
  TimelineStripLayout,
} from "./HistoryLayouts";

const BulletBoard: React.FC<{
  items: string[];
  enterMs: number;
  sceneStartMs: number;
  sfxPath?: string | null;
}> = ({ items, enterMs, sceneStartMs, sfxPath }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const startF = Math.max(0, msToFrame(enterMs - sceneStartMs, fps));

  return (
    <div
      style={{
        backgroundColor: THEME.paperCard,
        border: `5px solid ${THEME.ink}`,
        borderRadius: 20,
        padding: "32px 38px",
        boxShadow: `10px 10px 0px ${THEME.ink}`,
        minWidth: 520,
        maxWidth: 640,
      }}
    >
      {sfxPath && (
        <Sequence from={startF} layout="none">
          <Audio src={staticFile(sfxPath)} volume={0.16} />
        </Sequence>
      )}
      <div
        style={{
          fontSize: 22,
          fontWeight: 900,
          letterSpacing: "0.1em",
          color: THEME.blue,
          marginBottom: 18,
          borderBottom: `3px dashed ${THEME.paperBorder}`,
          paddingBottom: 10,
        }}
      >
        DEPLOYMENT CHECKLIST
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 22 }}>
        {items.map((item, idx) => {
          const itemEnter = startF + idx * 14;
          const lf = frame - itemEnter;
          const sp = spring({
            frame: Math.max(0, lf),
            fps,
            config: { damping: 14, stiffness: 180 },
          });
          const tx = interpolate(sp, [0, 1], [-40, 0]);
          const op = lf >= 0 ? interpolate(lf, [0, 5], [0, 1], { extrapolateRight: "clamp" }) : 0;
          return (
            <div
              key={item}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 18,
                opacity: op,
                transform: `translate3d(${tx}px, 0, 0)`,
              }}
            >
              <div
                style={{
                  width: 38,
                  height: 38,
                  borderRadius: 10,
                  backgroundColor: THEME.yellow,
                  border: `3.5px solid ${THEME.ink}`,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 24,
                  fontWeight: 900,
                  color: THEME.ink,
                  flexShrink: 0,
                }}
              >
                {idx + 1}
              </div>
              <span
                style={{
                  fontSize: 32,
                  fontWeight: 800,
                  color: THEME.ink,
                  lineHeight: 1.15,
                }}
              >
                {item}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const renderHeader = (title: string | null | undefined, isRichBg: boolean) => {
  if (!title) return null;
  if (isRichBg) {
    return (
      <div
        style={{
          position: "absolute",
          top: 44,
          left: 68,
          display: "flex",
          alignItems: "center",
          gap: 12,
          padding: "10px 22px",
          backgroundColor: "rgba(28, 28, 30, 0.78)",
          border: `3px solid rgba(255, 253, 248, 0.45)`,
          borderRadius: 999,
          boxShadow: "0 6px 18px rgba(0,0,0,0.28)",
        }}
      >
        <div
          style={{
            width: 12,
            height: 24,
            backgroundColor: THEME.yellow,
            borderRadius: 3,
          }}
        />
        <span
          style={{
            fontSize: 24,
            fontWeight: 900,
            letterSpacing: "0.09em",
            color: THEME.paperCard,
            textTransform: "uppercase",
          }}
        >
          {title}
        </span>
      </div>
    );
  }
  return (
    <div
      style={{
        position: "absolute",
        top: 52,
        left: 96,
        display: "flex",
        alignItems: "center",
        gap: 14,
      }}
    >
      <div
        style={{
          width: 14,
          height: 36,
          backgroundColor: THEME.red,
          borderRadius: 4,
        }}
      />
      <span
        style={{
          fontSize: 28,
          fontWeight: 900,
          letterSpacing: "0.09em",
          color: THEME.inkMuted,
          textTransform: "uppercase",
        }}
      >
        {title}
      </span>
    </div>
  );
};

const findBySlot = (elements: SceneElement[], slot: SceneElement["slot"]) =>
  elements.find((e) => e.slot === slot);

const renderAsset = (
  el: SceneElement | undefined,
  sceneStartMs: number,
  size: number,
  forceSticker?: boolean
) => {
  if (!el || !el.asset_path) return null;
  return (
    <AnimatedAsset
      key={el.id}
      assetPath={el.asset_path}
      accessoryPath={el.accessory_path}
      enterMs={el.enter_ms}
      sceneStartMs={sceneStartMs}
      animation={el.animation}
      size={size}
      scale={el.scale ?? 1}
      yOffset={el.y_offset ?? 0}
      flipX={el.flip_x ?? false}
      lineBoil={el.line_boil ?? true}
      stickerOutline={forceSticker ?? el.sticker_outline ?? false}
      sfxPath={el.sfx_path}
      label={el.label}
    />
  );
};

const renderText = (el: SceneElement | undefined, sceneStartMs: number) => {
  if (!el || !el.text) return null;
  return (
    <KineticText
      key={el.id}
      text={el.text}
      styleType={el.style ?? "headline"}
      enterMs={el.enter_ms}
      sceneStartMs={sceneStartMs}
      animation={el.animation}
      sfxPath={el.sfx_path}
    />
  );
};

const ChapterSlate: React.FC<{ scene: Scene }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 130 } });
  const ruleWidth = interpolate(frame, [4, 18], [0, 340], { extrapolateRight: "clamp" });
  const ty = interpolate(sp, [0, 1], [32, 0]);
  const op = interpolate(frame, [0, 8], [0, 1], { extrapolateRight: "clamp" });

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 20,
        opacity: op,
        transform: `translate3d(0, ${ty}px, 0)`,
        padding: "0 120px",
        textAlign: "center",
      }}
    >
      {scene.chapter_number && (
        <div
          style={{
            padding: "10px 30px",
            backgroundColor: THEME.yellow,
            color: THEME.ink,
            border: `4px solid ${THEME.ink}`,
            borderRadius: 999,
            fontFamily: THEME.fontBody,
            fontSize: 28,
            fontWeight: 900,
            letterSpacing: "0.14em",
            boxShadow: `6px 6px 0px ${THEME.ink}`,
          }}
        >
          {scene.chapter_number}
        </div>
      )}
      <div
        style={{
          fontFamily: THEME.fontStamp,
          fontSize: 102,
          letterSpacing: "0.04em",
          color: THEME.paperCard,
          textShadow: `0 6px 0 ${THEME.ink}, 0 12px 32px rgba(0,0,0,0.55)`,
          lineHeight: 1.02,
          textTransform: "uppercase",
        }}
      >
        {scene.title}
      </div>
      <div
        style={{
          width: ruleWidth,
          height: 8,
          backgroundColor: THEME.red,
          borderRadius: 4,
          boxShadow: `0 3px 0 ${THEME.ink}`,
        }}
      />
      {scene.chapter_subtitle && (
        <div
          style={{
            fontFamily: THEME.fontBody,
            fontSize: 34,
            fontWeight: 700,
            color: THEME.paper,
            letterSpacing: "0.04em",
            textShadow: "0 3px 12px rgba(0,0,0,0.65)",
            marginTop: 6,
          }}
        >
          {scene.chapter_subtitle}
        </div>
      )}
    </div>
  );
};

export const SceneRenderer: React.FC<{ scene: Scene; durationFrames: number }> = ({
  scene,
  durationFrames,
}) => {
  const s = scene.start_ms;
  const els = scene.elements;
  const isRichBg = scene.background?.kind === "image" || scene.background?.kind === "video";

  const topBanner = findBySlot(els, "top_banner");
  const bottomBadge = findBySlot(els, "bottom_badge");

  let stage: React.ReactNode = null;

  if (scene.layout === "chapter_card") {
    stage = <ChapterSlate scene={scene} />;
  } else if (scene.layout === "timeline_strip") {
    stage = (
      <TimelineStripLayout
        milestones={scene.milestones ?? []}
        elements={els}
        sceneStartMs={s}
        isRichBg={isRichBg}
      />
    );
  } else if (scene.layout === "newspaper_flash" && scene.newspaper) {
    stage = <NewspaperFlashLayout newspaper={scene.newspaper} />;
  } else if (scene.layout === "stat_counter") {
    stage = <StatCounterLayout stats={scene.stats ?? []} />;
  } else if (scene.layout === "map_route" && scene.map_route) {
    stage = (
      <MapRouteLayout
        mapRoute={scene.map_route}
        elements={els}
        sceneStartMs={s}
        isRichBg={isRichBg}
      />
    );
  } else if (scene.layout === "dialogue_bubbles") {
    stage = (
      <DialogueBubblesLayout
        dialogue={scene.dialogue ?? []}
        elements={els}
        sceneStartMs={s}
        isRichBg={isRichBg}
      />
    );
  } else if (scene.layout === "character_dossier" && scene.dossier) {
    stage = <CharacterDossierLayout dossier={scene.dossier} />;
  } else if (scene.layout === "quote_card" && scene.quote) {
    stage = <QuoteCardLayout quote={scene.quote} />;
  } else if (scene.layout === "narrator_bg" || scene.layout === "clip_narrator") {
    const navLeft = findBySlot(els, "narrator_left");
    const navRight = findBySlot(els, "narrator_right");
    const floatProp = findBySlot(els, "float_prop");
    const narratorSize = scene.layout === "clip_narrator" ? 410 : 430;
    const propSize = scene.layout === "clip_narrator" ? 310 : 340;
    stage = (
      <>
        {navLeft && (
          <div style={{ position: "absolute", left: 86, bottom: 185 }}>
            {renderAsset(navLeft, s, narratorSize, true)}
          </div>
        )}
        {navRight && (
          <div style={{ position: "absolute", right: 86, bottom: 185 }}>
            {renderAsset(navRight, s, narratorSize, true)}
          </div>
        )}
        {floatProp && (
          <div
            style={{
              position: "absolute",
              ...(navRight ? { left: 120 } : { right: 120 }),
              bottom: 215,
            }}
          >
            {renderAsset(floatProp, s, propSize, true)}
          </div>
        )}
      </>
    );
  } else if (scene.layout === "single_center") {
    const heroL = findBySlot(els, "hero_left");
    const heroR = findBySlot(els, "hero_right");
    stage = (
      <div
        style={{
          position: "absolute",
          top: 230,
          bottom: 220,
          left: 110,
          right: 110,
          display: "flex",
          alignItems: "flex-end",
          justifyContent: "space-around",
        }}
      >
        {renderAsset(heroL, s, 430)}
        <div
          style={{
            alignSelf: "center",
            fontFamily: THEME.fontStamp,
            fontSize: 64,
            color: THEME.red,
            padding: "8px 20px",
            transform: "rotate(-6deg)",
          }}
        >
          VS
        </div>
        {renderAsset(heroR, s, 430)}
      </div>
    );
  } else if (scene.layout === "split_compare") {
    const leftEl = findBySlot(els, "left");
    const rightEl = findBySlot(els, "right");
    const accLeft = findBySlot(els, "accent_left");
    const accRight = findBySlot(els, "accent_right");
    stage = (
      <div
        style={{
          position: "absolute",
          top: 138,
          bottom: 235,
          left: 96,
          right: 96,
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 56,
        }}
      >
        <div
          style={{
            backgroundColor: THEME.paperCard,
            border: `5px solid ${THEME.ink}`,
            borderRadius: 24,
            boxShadow: `10px 10px 0px ${THEME.ink}`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "24px 32px 30px",
            position: "relative",
          }}
        >
          {scene.left_label && (
            <div style={{ fontSize: 28, fontWeight: 900, letterSpacing: "0.08em", color: THEME.blue }}>
              {scene.left_label}
            </div>
          )}
          <div style={{ display: "flex", alignItems: "center", justifyContent: "center", flex: 1 }}>
            {renderAsset(leftEl, s, 440)}
          </div>
          {accLeft && accLeft.type === "kinetic_text" && (
            <div style={{ marginTop: 8 }}>{renderText(accLeft, s)}</div>
          )}
          {accLeft && accLeft.type !== "kinetic_text" && (
            <div style={{ position: "absolute", right: 20, bottom: 20 }}>
              {renderAsset(accLeft, s, 210)}
            </div>
          )}
        </div>

        <div
          style={{
            backgroundColor: "#FFF6E6",
            border: `5px solid ${THEME.ink}`,
            borderRadius: 24,
            boxShadow: `10px 10px 0px ${THEME.red}`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "24px 32px 30px",
            position: "relative",
          }}
        >
          {scene.right_label && (
            <div style={{ fontSize: 28, fontWeight: 900, letterSpacing: "0.08em", color: THEME.red }}>
              {scene.right_label}
            </div>
          )}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 8,
              flex: 1,
            }}
          >
            {renderAsset(rightEl, s, accRight && accRight.type !== "kinetic_text" ? 375 : 430)}
            {accRight && accRight.type !== "kinetic_text" && renderAsset(accRight, s, 360)}
          </div>
          {accRight && accRight.type === "kinetic_text" && (
            <div style={{ marginTop: 8 }}>{renderText(accRight, s)}</div>
          )}
        </div>
      </div>
    );
  } else if (scene.layout === "whiteboard_list") {
    const leftChar = findBySlot(els, "left");
    const board = findBySlot(els, "board");
    const rightProp = findBySlot(els, "right");
    const mapCorner = findBySlot(els, "corner_top_right");
    stage = (
      <div
        style={{
          position: "absolute",
          top: 132,
          bottom: 240,
          left: 88,
          right: 88,
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 32,
        }}
      >
        <div style={{ display: "flex", alignItems: "flex-end", width: 440, justifyContent: "center" }}>
          {renderAsset(leftChar, s, 440)}
        </div>
        <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 18, transform: "scale(1.06)" }}>
          {board && board.items && (
            <BulletBoard
              items={board.items}
              enterMs={board.enter_ms}
              sceneStartMs={s}
              sfxPath={board.sfx_path}
            />
          )}
        </div>
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            gap: 12,
            width: 420,
          }}
        >
          {renderAsset(mapCorner, s, 310)}
          {renderAsset(rightProp, s, 330)}
        </div>
      </div>
    );
  } else if (scene.layout === "two_talk") {
    const leftEl = findBySlot(els, "left");
    const rightEl = findBySlot(els, "right");
    const centerSym = findBySlot(els, "center");
    stage = (
      <div
        style={{
          position: "absolute",
          top: 215,
          bottom: 225,
          left: 110,
          right: 110,
          display: "flex",
          alignItems: "flex-end",
          justifyContent: "space-between",
        }}
      >
        {renderAsset(leftEl, s, 420)}
        <div style={{ alignSelf: "center", marginBottom: 40 }}>
          {renderAsset(centerSym, s, 230)}
        </div>
        {renderAsset(rightEl, s, 430)}
      </div>
    );
  } else {
    const heroL = findBySlot(els, "hero_left");
    const centerEl = findBySlot(els, "center");
    const heroR = findBySlot(els, "hero_right");
    stage = (
      <div
        style={{
          position: "absolute",
          top: 220,
          bottom: 230,
          left: 100,
          right: 100,
          display: "flex",
          alignItems: "flex-end",
          justifyContent: "space-around",
          backgroundColor: "rgba(242, 201, 76, 0.14)",
          border: `5px dashed ${THEME.ink}`,
          borderRadius: 28,
          padding: "24px 42px 32px",
        }}
      >
        {renderAsset(heroL, s, 390)}
        <div style={{ alignSelf: "center", marginBottom: 30 }}>
          {renderAsset(centerEl, s, 300)}
        </div>
        {renderAsset(heroR, s, 390)}
      </div>
    );
  }

  return (
    <TransitionWrapper
      transition={scene.transition ?? "none"}
      sfxPath={scene.transition_sfx_path}
    >
      <CameraRig
        camera={scene.camera}
        sceneStartMs={s}
        sceneDurationFrames={durationFrames}
      >
        <BackgroundLayer background={scene.background} durationFrames={durationFrames} />
        {scene.layout !== "chapter_card" && renderHeader(scene.title, isRichBg)}
        {stage}
        {topBanner && (
          <div
            style={{
              position: "absolute",
              top:
                scene.layout === "single_center" ||
                scene.layout === "meme_cutaway" ||
                scene.layout === "two_talk" ||
                scene.layout === "narrator_bg" ||
                scene.layout === "clip_narrator"
                  ? 96
                  : 46,
              left: 0,
              right: 0,
              display: "flex",
              justifyContent: "center",
              pointerEvents: "none",
            }}
          >
            {renderText(topBanner, s)}
          </div>
        )}
        {bottomBadge && (
          <div
            style={{
              position: "absolute",
              bottom: 158,
              left: 0,
              right: 0,
              display: "flex",
              justifyContent: "center",
              pointerEvents: "none",
            }}
          >
            {renderText(bottomBadge, s)}
          </div>
        )}
      </CameraRig>
    </TransitionWrapper>
  );
};
