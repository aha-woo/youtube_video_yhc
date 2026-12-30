import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { THEME } from "../theme";
import { PaperCanvas } from "../components/PaperCanvas";
import { ThumbnailConfig, TimelineFile } from "../types";
import defaultTimeline from "../../public/timeline.json";

const FALLBACK_THUMB: ThumbnailConfig = {
  badge: "1932",
  title_line1: "ARMY VS",
  title_line2: "EMUS",
  tag: "TRUE STORY!",
  left_asset: "stick_shocked",
  right_asset: "prop_emu",
  left_asset_path: "assets/svg/characters/stick_shocked.svg",
  right_asset_path: "assets/svg/props/prop_emu.svg",
};

const STICKER = [
  "drop-shadow(5px 0 0 #FFFDF8)",
  "drop-shadow(-5px 0 0 #FFFDF8)",
  "drop-shadow(0 5px 0 #FFFDF8)",
  "drop-shadow(0 -5px 0 #FFFDF8)",
  "drop-shadow(4px 4px 0 #FFFDF8)",
  "drop-shadow(-4px -4px 0 #FFFDF8)",
  "drop-shadow(0 12px 22px rgba(0,0,0,0.4))",
].join(" ");

export const VideoThumbnail: React.FC = () => {
  const tl = defaultTimeline as TimelineFile;
  const cfg = tl.meta.thumbnail ?? FALLBACK_THUMB;
  const hasBg = Boolean(cfg.background_path);
  const leftPath = cfg.left_asset_path ?? FALLBACK_THUMB.left_asset_path!;
  const rightPath = cfg.right_asset_path ?? FALLBACK_THUMB.right_asset_path!;

  return (
    <PaperCanvas>
      {/* Optional full-bleed historical background painting on right */}
      {hasBg && (
        <>
          <Img
            src={staticFile(cfg.background_path!)}
            style={{
              position: "absolute",
              inset: 0,
              width: "100%",
              height: "100%",
              objectFit: "cover",
            }}
          />
          <AbsoluteFill
            style={{
              backgroundColor: "rgba(22, 18, 14, 0.28)",
            }}
          />
          {/* Bold diagonal warm paper panel for ultra-legible headline */}
          <AbsoluteFill
            style={{
              background:
                "linear-gradient(110deg, #F6F1E7 0%, #F6F1E7 50%, rgba(246,241,231,0) 50.4%)",
            }}
          />
          <AbsoluteFill
            style={{
              background:
                "linear-gradient(110deg, rgba(217,78,59,0) 49.9%, #D94E3B 50.0%, #D94E3B 50.8%, rgba(217,78,59,0) 50.9%)",
            }}
          />
        </>
      )}

      {!hasBg && (
        <AbsoluteFill
          style={{
            background:
              "linear-gradient(122deg, rgba(246,241,231,0) 0%, rgba(246,241,231,0) 53%, rgba(242,201,76,0.42) 53.3%, rgba(242,201,76,0.42) 100%)",
          }}
        />
      )}

      {/* Top-left curiosity eyebrow badge */}
      <div
        style={{
          position: "absolute",
          top: 32,
          left: 48,
          padding: "8px 24px",
          backgroundColor: THEME.ink,
          color: THEME.yellow,
          fontFamily: THEME.fontStamp,
          fontSize: 40,
          letterSpacing: "0.08em",
          borderRadius: 12,
          transform: "rotate(-3deg)",
          boxShadow: `6px 6px 0px ${THEME.red}`,
          zIndex: 5,
        }}
      >
        {cfg.badge}
      </div>

      {/* Main oversized CTR punch title */}
      <div
        style={{
          position: "absolute",
          top: 112,
          left: 46,
          display: "flex",
          flexDirection: "column",
          alignItems: "flex-start",
          zIndex: 5,
          maxWidth: 640,
        }}
      >
        <div
          style={{
            fontFamily: THEME.fontStamp,
            fontSize:
              cfg.title_line1.length >= 12
                ? 76
                : cfg.title_line1.length >= 9
                ? 94
                : 108,
            lineHeight: 0.94,
            color: THEME.ink,
            letterSpacing: "0.02em",
            textShadow: `5px 5px 0px ${THEME.paperCard}`,
            whiteSpace: "nowrap",
          }}
        >
          {cfg.title_line1}
        </div>
        <div
          style={{
            fontFamily: THEME.fontStamp,
            fontSize:
              cfg.title_line2.length >= 12
                ? 84
                : cfg.title_line2.length >= 10
                ? 104
                : cfg.title_line2.length >= 8
                ? 128
                : 158,
            lineHeight: 0.92,
            color: THEME.red,
            letterSpacing: "0.02em",
            textShadow: `7px 7px 0px ${THEME.ink}`,
            marginTop: 6,
            whiteSpace: "nowrap",
          }}
        >
          {cfg.title_line2}
        </div>
      </div>

      {/* Left foreground character (+ optional theme accessory inside unified sticker outline) */}
      <div
        style={{
          position: "absolute",
          left: 112,
          bottom: 4,
          width: 348,
          height: 348,
          filter: hasBg ? STICKER : undefined,
          zIndex: 4,
        }}
      >
        <Img
          src={staticFile(leftPath)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "contain",
          }}
        />
        {cfg.left_accessory_path && (
          <Img
            src={staticFile(cfg.left_accessory_path)}
            style={{
              position: "absolute",
              inset: 0,
              width: "100%",
              height: "100%",
              objectFit: "contain",
              pointerEvents: "none",
            }}
          />
        )}
      </div>

      {/* Right foreground prop/enemy */}
      <Img
        src={staticFile(rightPath)}
        style={{
          position: "absolute",
          right: 42,
          bottom: 16,
          width: 430,
          height: 430,
          objectFit: "contain",
          transform: "rotate(-5deg)",
          filter: hasBg ? STICKER : undefined,
          zIndex: 4,
        }}
      />

      {/* High-contrast mobile-legible corner stamp */}
      <div
        style={{
          position: "absolute",
          right: 44,
          top: 34,
          backgroundColor: THEME.yellow,
          border: `6px solid ${THEME.ink}`,
          borderRadius: 18,
          padding: "10px 26px",
          fontFamily: THEME.fontStamp,
          fontSize: cfg.tag.length >= 12 ? 38 : 48,
          letterSpacing: "0.04em",
          color: THEME.ink,
          transform: "rotate(5deg)",
          boxShadow: `8px 8px 0px ${THEME.red}`,
          zIndex: 5,
          whiteSpace: "nowrap",
        }}
      >
        {cfg.tag}
      </div>
    </PaperCanvas>
  );
};
