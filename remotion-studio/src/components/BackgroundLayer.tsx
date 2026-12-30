import React from "react";
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { BackgroundConfig } from "../types";

interface BackgroundLayerProps {
  background?: BackgroundConfig;
  durationFrames: number;
}

export const BackgroundLayer: React.FC<BackgroundLayerProps> = ({
  background,
  durationFrames,
}) => {
  const frame = useCurrentFrame();
  if (!background || background.kind === "paper" || !background.file) {
    return null;
  }

  const p = Math.min(1, Math.max(0, frame / Math.max(1, durationFrames)));
  const kb = background.ken_burns ?? "zoom_in";
  let scale = 1.04;
  let tx = 0;
  if (kb === "zoom_in") {
    scale = interpolate(p, [0, 1], [1.0, 1.09]);
  } else if (kb === "zoom_out") {
    scale = interpolate(p, [0, 1], [1.10, 1.01]);
  } else if (kb === "pan_left") {
    scale = 1.08;
    tx = interpolate(p, [0, 1], [32, -32]);
  } else if (kb === "pan_right") {
    scale = 1.08;
    tx = interpolate(p, [0, 1], [-32, 32]);
  } else {
    scale = 1.0;
  }

  const dim = background.dim ?? 0.28;

  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#1E1A16" }}>
      {background.kind === "image" ? (
        <Img
          src={staticFile(background.file)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `translate3d(${tx}px, 0, 0) scale(${scale})`,
            transformOrigin: "50% 45%",
          }}
        />
      ) : (
        <OffthreadVideo
          src={staticFile(background.file)}
          muted
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${scale})`,
          }}
        />
      )}

      {/* Readability dim + soft editorial warm vignette */}
      <AbsoluteFill
        style={{
          backgroundColor: `rgba(22, 18, 14, ${dim})`,
          pointerEvents: "none",
        }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(16,13,10,0.42) 0%, rgba(16,13,10,0.04) 24%, rgba(16,13,10,0.08) 68%, rgba(16,13,10,0.58) 100%)",
          pointerEvents: "none",
        }}
      />
      {/* Crisp subtle editorial frame */}
      <div
        style={{
          position: "absolute",
          inset: 24,
          border: "3px solid rgba(255, 253, 248, 0.24)",
          borderRadius: 18,
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
