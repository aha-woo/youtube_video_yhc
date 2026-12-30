import React from "react";
import { AbsoluteFill } from "remotion";
import { THEME } from "../theme";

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
      {/* Organic paper grain via SVG feTurbulence */}
      <svg
        width="100%"
        height="100%"
        style={{ position: "absolute", inset: 0, opacity: 0.09, pointerEvents: "none" }}
      >
        <filter id="paper-grain">
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.72"
            numOctaves="2"
            stitchTiles="stitch"
          />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#paper-grain)" />
      </svg>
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
