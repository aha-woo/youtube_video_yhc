import React from "react";
import { AbsoluteFill } from "remotion";
import { THEME } from "../theme";
import paperGrainTile from "../assets/paper_grain_tile.png";

export const PaperCanvas: React.FC<{ children?: React.ReactNode }> = ({ children }) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: THEME.paper,
        fontFamily: THEME.fontBody,
        color: THEME.ink,
        overflow: "hidden",
      }}
    >
      {/* Subtle warm radial wash */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 50% 42%, rgba(255,253,248,0.65) 0%, rgba(246,241,231,0) 68%, rgba(210,196,172,0.38) 100%)",
          pointerEvents: "none",
        }}
      />
      {/* Delicate ruled notebook grid */}
      <AbsoluteFill
        style={{
          backgroundImage:
            "linear-gradient(to right, rgba(43,91,132,0.045) 1px, transparent 1px), linear-gradient(to bottom, rgba(43,91,132,0.045) 1px, transparent 1px)",
          backgroundSize: "64px 64px",
          pointerEvents: "none",
        }}
      />
      {/* Pre-baked static paper grain tile (replaces per-frame SVG feTurbulence for 2-4x faster renders) */}
      <AbsoluteFill
        style={{
          backgroundImage: `url(${paperGrainTile})`,
          backgroundRepeat: "repeat",
          backgroundSize: "256px 256px",
          pointerEvents: "none",
        }}
      />
      {/* Hand-drawn margin frame */}
      <div
        style={{
          position: "absolute",
          inset: 24,
          border: `3px solid rgba(28,28,30,0.09)`,
          borderRadius: 18,
          pointerEvents: "none",
        }}
      />
      {children}
    </AbsoluteFill>
  );
};
