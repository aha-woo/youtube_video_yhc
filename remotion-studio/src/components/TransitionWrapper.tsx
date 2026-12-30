import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { TransitionType } from "../types";
import { THEME } from "../theme";

interface TransitionWrapperProps {
  transition?: TransitionType;
  sfxPath?: string | null;
  children: React.ReactNode;
}

export const TransitionWrapper: React.FC<TransitionWrapperProps> = ({
  transition = "none",
  sfxPath,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  let opacity = 1;
  let clipPath: string | undefined = undefined;
  let scale = 1;
  let showWipeBar = false;
  let wipePct = 100;

  if (transition === "fade_paper") {
    opacity = interpolate(frame, [0, 9], [0, 1], { extrapolateRight: "clamp" });
  } else if (transition === "wipe_left") {
    const sp = spring({
      frame,
      fps,
      config: { damping: 18, stiffness: 165, mass: 0.7 },
    });
    wipePct = interpolate(sp, [0, 1], [0, 100], { extrapolateRight: "clamp" });
    clipPath = `inset(0% ${Math.max(0, 100 - wipePct)}% 0% 0%)`;
    showWipeBar = wipePct > 1 && wipePct < 99;
  } else if (transition === "zoom_cut") {
    const sp = spring({
      frame,
      fps,
      config: { damping: 14, stiffness: 190, mass: 0.7 },
    });
    scale = interpolate(sp, [0, 1], [1.1, 1.0]);
    opacity = interpolate(frame, [0, 5], [0.25, 1], { extrapolateRight: "clamp" });
  }

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {sfxPath && (
        <Sequence from={0} layout="none">
          <Audio src={staticFile(sfxPath)} volume={0.18} />
        </Sequence>
      )}
      <AbsoluteFill
        style={{
          opacity,
          clipPath,
          transform: scale !== 1 ? `scale(${scale})` : undefined,
          transformOrigin: "50% 50%",
        }}
      >
        {children}
      </AbsoluteFill>
      {showWipeBar && (
        <div
          style={{
            position: "absolute",
            top: 0,
            bottom: 0,
            left: `${wipePct}%`,
            width: 10,
            backgroundColor: THEME.yellow,
            borderLeft: `4px solid ${THEME.ink}`,
            borderRight: `4px solid ${THEME.ink}`,
            transform: "translateX(-50%)",
            pointerEvents: "none",
          }}
        />
      )}
    </AbsoluteFill>
  );
};
