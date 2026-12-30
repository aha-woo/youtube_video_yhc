import React from "react";
import {
  Audio,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { AnimationType } from "../types";
import { THEME, msToFrame } from "../theme";

interface AnimatedAssetProps {
  assetPath: string;
  accessoryPath?: string | null;
  enterMs: number;
  sceneStartMs: number;
  animation: AnimationType;
  size: number;
  scale?: number;
  yOffset?: number;
  flipX?: boolean;
  lineBoil?: boolean;
  stickerOutline?: boolean;
  sfxPath?: string | null;
  label?: string | null;
}

const STICKER_FILTER = [
  "drop-shadow(5px 0 0 #FFFDF8)",
  "drop-shadow(-5px 0 0 #FFFDF8)",
  "drop-shadow(0 5px 0 #FFFDF8)",
  "drop-shadow(0 -5px 0 #FFFDF8)",
  "drop-shadow(4px 4px 0 #FFFDF8)",
  "drop-shadow(-4px -4px 0 #FFFDF8)",
  "drop-shadow(4px -4px 0 #FFFDF8)",
  "drop-shadow(-4px 4px 0 #FFFDF8)",
  "drop-shadow(0 12px 18px rgba(0,0,0,0.45))",
].join(" ");

export const AnimatedAsset: React.FC<AnimatedAssetProps> = ({
  assetPath,
  accessoryPath,
  enterMs,
  sceneStartMs,
  animation,
  size,
  scale = 1,
  yOffset = 0,
  flipX = false,
  lineBoil = true,
  stickerOutline = false,
  sfxPath,
  label,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enterFrame = Math.max(0, msToFrame(enterMs - sceneStartMs, fps));
  const localFrame = frame - enterFrame;

  const sp = spring({
    frame: Math.max(0, localFrame),
    fps,
    config: { damping: 12, stiffness: 155, mass: 0.8 },
  });

  const visible = localFrame >= 0;
  let tx = 0;
  let ty = 0;
  let animScale = 1;
  let rot = 0;
  let opacity = visible ? 1 : 0;
  let clipPath: string | undefined = undefined;

  if (visible) {
    switch (animation) {
      case "pop_in":
        animScale = interpolate(sp, [0, 1], [0.25, 1]);
        rot = interpolate(sp, [0, 1], [-8, 0]);
        opacity = interpolate(localFrame, [0, 4], [0, 1], { extrapolateRight: "clamp" });
        break;
      case "slide_left":
        tx = interpolate(sp, [0, 1], [-220, 0]);
        opacity = interpolate(localFrame, [0, 6], [0, 1], { extrapolateRight: "clamp" });
        break;
      case "slide_right":
        tx = interpolate(sp, [0, 1], [220, 0]);
        opacity = interpolate(localFrame, [0, 6], [0, 1], { extrapolateRight: "clamp" });
        break;
      case "slide_up":
        ty = interpolate(sp, [0, 1], [160, 0]);
        opacity = interpolate(localFrame, [0, 6], [0, 1], { extrapolateRight: "clamp" });
        break;
      case "draw_on": {
        const reveal = interpolate(localFrame, [0, 14], [100, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
        clipPath = `inset(0% ${reveal}% 0% 0%)`;
        opacity = 1;
        break;
      }
    }
  }

  const bobY = visible ? Math.sin((localFrame / fps) * 3.1) * 4.5 : 0;
  const bobRot = visible ? Math.sin((localFrame / fps) * 1.9) * 0.9 : 0;
  const finalScale = scale * animScale;

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "flex-end",
        opacity,
        transform: `translate3d(${tx}px, ${ty + bobY + yOffset}px, 0) rotate(${rot + bobRot}deg) scale(${finalScale})`,
        transformOrigin: "50% 85%",
        willChange: "transform, opacity",
      }}
    >
      {sfxPath && (
        <Sequence from={enterFrame} layout="none">
          <Audio src={staticFile(sfxPath)} volume={0.18} />
        </Sequence>
      )}
      {/* Outer wrapper applies crisp white sticker contour AFTER Line Boil */}
      <div
        style={{
          width: size,
          height: size,
          clipPath,
          filter: stickerOutline ? STICKER_FILTER : undefined,
        }}
      >
        <div
          style={{
            position: "relative",
            width: "100%",
            height: "100%",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            filter: lineBoil ? "url(#line-boil)" : undefined,
          }}
        >
          <Img
            src={staticFile(assetPath)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "contain",
              transform: flipX ? "scaleX(-1)" : undefined,
            }}
          />
          {accessoryPath && (
            <Img
              src={staticFile(accessoryPath)}
              style={{
                position: "absolute",
                inset: 0,
                width: "100%",
                height: "100%",
                objectFit: "contain",
                transform: flipX ? "scaleX(-1)" : undefined,
                pointerEvents: "none",
              }}
            />
          )}
        </div>
      </div>
      {label && (
        <div
          style={{
            marginTop: 8,
            padding: "6px 18px",
            backgroundColor: THEME.paperCard,
            border: `3.5px solid ${THEME.ink}`,
            borderRadius: 999,
            fontSize: 22,
            fontWeight: 900,
            letterSpacing: "0.06em",
            color: THEME.ink,
            boxShadow: `4px 4px 0px ${THEME.ink}`,
            whiteSpace: "nowrap",
          }}
        >
          {label}
        </div>
      )}
    </div>
  );
};
