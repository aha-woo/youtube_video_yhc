import React from "react";
import { useCurrentFrame } from "remotion";

export const LineBoilFilter: React.FC<{ id?: string; scale?: number }> = ({
  id = "line-boil",
  scale = 3.0,
}) => {
  const frame = useCurrentFrame();
  // Step seed every 4 frames (~7.5fps hand-drawn boil at 30fps)
  const seed = Math.floor(frame / 4) % 97;

  return (
    <svg
      width="0"
      height="0"
      style={{ position: "absolute", width: 0, height: 0, pointerEvents: "none" }}
      aria-hidden
    >
      <defs>
        <filter
          id={id}
          x="-12%"
          y="-12%"
          width="124%"
          height="124%"
          colorInterpolationFilters="sRGB"
        >
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.022"
            numOctaves="2"
            seed={seed}
            result="noise"
          />
          <feDisplacementMap
            in="SourceGraphic"
            in2="noise"
            scale={scale}
            xChannelSelector="R"
            yChannelSelector="G"
          />
        </filter>
      </defs>
    </svg>
  );
};
