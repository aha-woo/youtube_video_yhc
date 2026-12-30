import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { CameraConfig } from "../types";
import { msToFrame } from "../theme";

interface CameraRigProps {
  camera: CameraConfig;
  sceneStartMs: number;
  sceneDurationFrames: number;
  children: React.ReactNode;
}

export const CameraRig: React.FC<CameraRigProps> = ({
  camera,
  sceneStartMs,
  sceneDurationFrames,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = Math.min(1, Math.max(0, frame / Math.max(1, sceneDurationFrames)));
  const zoom = interpolate(progress, [0, 1], [camera.zoom_from, camera.zoom_to]);
  const panX = interpolate(progress, [0, 1], [0, camera.pan_x ?? 0]);
  const panY = interpolate(progress, [0, 1], [0, camera.pan_y ?? 0]);

  let shakeX = 0;
  let shakeY = 0;
  let shakeRot = 0;
  if (camera.shake_at_ms !== null && camera.shake_at_ms !== undefined) {
    const shakeStart = msToFrame(camera.shake_at_ms - sceneStartMs, fps);
    const dt = frame - shakeStart;
    if (dt >= 0 && dt < 16) {
      const decay = Math.exp(-dt * 0.24);
      shakeX = Math.sin(dt * 2.9) * 14 * decay;
      shakeY = Math.cos(dt * 3.7) * 9 * decay;
      shakeRot = Math.sin(dt * 2.4) * 0.7 * decay;
    }
  }

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        position: "relative",
        transformOrigin: "50% 46%",
        transform: `translate3d(${panX + shakeX}px, ${panY + shakeY}px, 0) scale(${zoom}) rotate(${shakeRot}deg)`,
        willChange: "transform",
      }}
    >
      {children}
    </div>
  );
};
