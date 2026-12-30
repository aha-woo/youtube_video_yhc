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
import { AnimationType, TextStyle } from "../types";
import { THEME, msToFrame } from "../theme";

interface KineticTextProps {
  text: string;
  styleType: TextStyle;
  enterMs: number;
  sceneStartMs: number;
  animation?: AnimationType;
  sfxPath?: string | null;
}

export const KineticText: React.FC<KineticTextProps> = ({
  text,
  styleType,
  enterMs,
  sceneStartMs,
  sfxPath,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enterFrame = Math.max(0, msToFrame(enterMs - sceneStartMs, fps));
  const localFrame = frame - enterFrame;

  const visible = localFrame >= 0;
  const sp = spring({
    frame: Math.max(0, localFrame),
    fps,
    config:
      styleType === "stamp_red"
        ? { damping: 10, stiffness: 220, mass: 0.7 }
        : { damping: 14, stiffness: 160, mass: 0.8 },
  });

  if (!visible && !sfxPath) {
    return null;
  }

  let content: React.ReactNode = null;
  if (visible) {
    if (styleType === "stamp_red") {
      const scale = interpolate(sp, [0, 1], [1.9, 1]);
      const opacity = interpolate(localFrame, [0, 3], [0, 1], { extrapolateRight: "clamp" });
      content = (
        <div
          style={{
            opacity,
            transform: `scale(${scale}) rotate(-2.5deg)`,
            padding: "14px 36px",
            border: `7px solid ${THEME.red}`,
            borderRadius: 12,
            backgroundColor: "rgba(255, 253, 248, 0.94)",
            color: THEME.red,
            fontFamily: THEME.fontStamp,
            fontSize: 58,
            letterSpacing: "0.06em",
            textTransform: "uppercase",
            boxShadow: `6px 6px 0px rgba(217, 78, 59, 0.25)`,
            whiteSpace: "nowrap",
            lineHeight: 1.05,
          }}
        >
          {text}
        </div>
      );
    } else if (styleType === "highlight_yellow") {
      const sweep = interpolate(localFrame, [0, 6], [0, 100], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
      const ty = interpolate(sp, [0, 1], [28, 0]);
      content = (
        <div
          style={{
            position: "relative",
            display: "inline-block",
            padding: "10px 28px",
            transform: `translate3d(0, ${ty}px, 0) rotate(-0.6deg)`,
          }}
        >
          <div
            style={{
              position: "absolute",
              inset: 0,
              backgroundColor: THEME.yellow,
              borderRadius: 10,
              border: `3.5px solid ${THEME.ink}`,
              boxShadow: `5px 5px 0px ${THEME.ink}`,
              clipPath: `inset(0% ${100 - sweep}% 0% 0%)`,
            }}
          />
          <span
            style={{
              position: "relative",
              fontFamily: THEME.fontBody,
              fontSize: 34,
              fontWeight: 900,
              letterSpacing: "0.05em",
              color: THEME.ink,
              whiteSpace: "nowrap",
            }}
          >
            {text}
          </span>
        </div>
      );
    } else if (styleType === "stat_big") {
      const scale = interpolate(sp, [0, 1], [0.5, 1]);
      content = (
        <div
          style={{
            transform: `scale(${scale})`,
            padding: "12px 26px",
            backgroundColor: THEME.red,
            color: THEME.paperCard,
            borderRadius: 14,
            border: `4px solid ${THEME.ink}`,
            boxShadow: `6px 6px 0px ${THEME.ink}`,
            fontFamily: THEME.fontStamp,
            fontSize: 48,
            letterSpacing: "0.04em",
            whiteSpace: "nowrap",
          }}
        >
          {text}
        </div>
      );
    } else {
      content = (
        <div
          style={{
            fontFamily: THEME.fontStamp,
            fontSize: 46,
            color: THEME.ink,
            letterSpacing: "0.04em",
            whiteSpace: "nowrap",
          }}
        >
          {text}
        </div>
      );
    }
  }

  return (
    <>
      {sfxPath && (
        <Sequence from={enterFrame} layout="none">
          <Audio src={staticFile(sfxPath)} volume={0.45} />
        </Sequence>
      )}
      {content}
    </>
  );
};
