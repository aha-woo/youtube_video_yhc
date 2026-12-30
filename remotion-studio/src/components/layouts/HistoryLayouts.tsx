import React from "react";
import {
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { NewspaperConfig, Scene, SceneElement, StatItem, TimelineMilestone } from "../../types";
import { THEME } from "../../theme";
import { AnimatedAsset } from "../AnimatedAsset";

const ACCENT_MAP = {
  red: THEME.red,
  blue: THEME.blue,
  yellow: THEME.yellow,
} as const;

export const TimelineStripLayout: React.FC<{
  milestones: TimelineMilestone[];
  elements: SceneElement[];
  sceneStartMs: number;
  isRichBg: boolean;
}> = ({ milestones, elements, sceneStartMs, isRichBg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const count = Math.max(1, milestones.length);
  const progressPct = interpolate(frame, [4, 34], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const navLeft = elements.find((e) => e.slot === "narrator_left");
  const navRight = elements.find((e) => e.slot === "narrator_right");

  const padLeft = navLeft ? 340 : 110;
  const padRight = navRight ? 340 : 110;

  return (
    <>
      <div
        style={{
          position: "absolute",
          top: 150,
          bottom: 225,
          left: padLeft,
          right: padRight,
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
        }}
      >
        <div style={{ position: "relative", width: "100%", height: 420 }}>
          {/* Base horizontal ink track */}
          <div
            style={{
              position: "absolute",
              left: 48,
              right: 48,
              top: 170,
              height: 10,
              borderRadius: 999,
              backgroundColor: isRichBg ? "rgba(255,253,248,0.35)" : "rgba(28,28,30,0.16)",
              border: `2.5px solid ${THEME.ink}`,
            }}
          />
          {/* Animated red progress fill */}
          <div
            style={{
              position: "absolute",
              left: 48,
              top: 170,
              height: 10,
              borderRadius: 999,
              backgroundColor: THEME.red,
              width: `calc((100% - 96px) * ${progressPct / 100})`,
            }}
          />

          {/* Milestone columns */}
          <div
            style={{
              position: "relative",
              display: "grid",
              gridTemplateColumns: `repeat(${count}, 1fr)`,
              gap: 28,
              height: "100%",
              zIndex: 2,
            }}
          >
            {milestones.map((m, idx) => {
              const enterF = 6 + idx * 7;
              const lf = frame - enterF;
              const sp = spring({
                frame: Math.max(0, lf),
                fps,
                config: { damping: 13, stiffness: 175, mass: 0.75 },
              });
              const op = lf >= 0 ? interpolate(lf, [0, 5], [0, 1], { extrapolateRight: "clamp" }) : 0;
              const ty = interpolate(sp, [0, 1], [28, 0]);
              const dotScale = interpolate(sp, [0, 1], [0.2, 1]);
              const hl = Boolean(m.highlight);

              return (
                <div
                  key={`${m.year}-${idx}`}
                  style={{
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    position: "relative",
                    opacity: op,
                    transform: `translate3d(0, ${ty}px, 0)`,
                  }}
                >
                  {/* Year pill above axis */}
                  <div
                    style={{
                      position: "absolute",
                      top: 66,
                      padding: hl ? "12px 28px" : "9px 22px",
                      borderRadius: 999,
                      backgroundColor: hl ? THEME.yellow : THEME.ink,
                      color: hl ? THEME.ink : THEME.paperCard,
                      border: `4px solid ${hl ? THEME.red : THEME.ink}`,
                      boxShadow: hl ? `6px 6px 0px ${THEME.red}` : `5px 5px 0px rgba(28,28,30,0.22)`,
                      fontFamily: THEME.fontStamp,
                      fontSize: hl ? 40 : 32,
                      letterSpacing: "0.05em",
                      whiteSpace: "nowrap",
                    }}
                  >
                    {m.year}
                  </div>

                  {/* Connector tick */}
                  <div
                    style={{
                      position: "absolute",
                      top: 128,
                      width: 5,
                      height: 100,
                      backgroundColor: hl ? THEME.red : THEME.ink,
                      borderRadius: 3,
                    }}
                  />

                  {/* Axis node dot */}
                  <div
                    style={{
                      position: "absolute",
                      top: 155,
                      width: hl ? 40 : 32,
                      height: hl ? 40 : 32,
                      borderRadius: "50%",
                      backgroundColor: hl ? THEME.red : THEME.paperCard,
                      border: `5px solid ${THEME.ink}`,
                      transform: `scale(${dotScale})`,
                      boxShadow: hl ? `0 0 0 7px rgba(242,201,76,0.55)` : undefined,
                      zIndex: 3,
                    }}
                  />

                  {/* Milestone detail card below axis */}
                  <div
                    style={{
                      position: "absolute",
                      top: 224,
                      width: "100%",
                      backgroundColor: hl ? "#FFF6D6" : THEME.paperCard,
                      border: `${hl ? 5 : 4}px solid ${hl ? THEME.red : THEME.ink}`,
                      borderRadius: 18,
                      padding: "20px 20px",
                      boxShadow: `7px 7px 0px ${hl ? THEME.red : THEME.ink}`,
                      textAlign: "center",
                    }}
                  >
                    <div
                      style={{
                        fontFamily: THEME.fontBody,
                        fontSize: 27,
                        fontWeight: 900,
                        color: THEME.ink,
                        lineHeight: 1.2,
                      }}
                    >
                      {m.label}
                    </div>
                    {m.sublabel && (
                      <div
                        style={{
                          fontFamily: THEME.fontBody,
                          fontSize: 19,
                          fontWeight: 600,
                          color: THEME.inkMuted,
                          marginTop: 8,
                          lineHeight: 1.28,
                        }}
                      >
                        {m.sublabel}
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {navLeft && navLeft.asset_path && (
        <div style={{ position: "absolute", left: 48, bottom: 185 }}>
          <AnimatedAsset
            assetPath={navLeft.asset_path}
            enterMs={navLeft.enter_ms}
            sceneStartMs={sceneStartMs}
            animation={navLeft.animation}
            size={300}
            scale={navLeft.scale ?? 1}
            flipX={navLeft.flip_x ?? false}
            lineBoil={navLeft.line_boil ?? true}
            stickerOutline={isRichBg}
            sfxPath={navLeft.sfx_path}
          />
        </div>
      )}
      {navRight && navRight.asset_path && (
        <div style={{ position: "absolute", right: 48, bottom: 185 }}>
          <AnimatedAsset
            assetPath={navRight.asset_path}
            enterMs={navRight.enter_ms}
            sceneStartMs={sceneStartMs}
            animation={navRight.animation}
            size={300}
            scale={navRight.scale ?? 1}
            flipX={navRight.flip_x ?? false}
            lineBoil={navRight.line_boil ?? true}
            stickerOutline={isRichBg}
            sfxPath={navRight.sfx_path}
          />
        </div>
      )}
    </>
  );
};

export const NewspaperFlashLayout: React.FC<{ newspaper: NewspaperConfig }> = ({
  newspaper,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const slam = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 150, mass: 0.85 },
  });
  const scale = interpolate(slam, [0, 1], [0.35, 1.0]);
  const rotate = interpolate(slam, [0, 1], [-15, -1.4]);
  const opacity = interpolate(frame, [0, 5], [0, 1], { extrapolateRight: "clamp" });

  const stampF = frame - 16;
  const stampSp = spring({
    frame: Math.max(0, stampF),
    fps,
    config: { damping: 10, stiffness: 240, mass: 0.65 },
  });
  const stampScale = interpolate(stampSp, [0, 1], [2.1, 1.0]);
  const stampOp = stampF >= 0 ? interpolate(stampF, [0, 3], [0, 1], { extrapolateRight: "clamp" }) : 0;

  return (
    <div
      style={{
        position: "absolute",
        top: 90,
        bottom: 180,
        left: 0,
        right: 0,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          position: "relative",
          width: 1360,
          backgroundColor: "#F5ECD7",
          border: `5px solid ${THEME.ink}`,
          borderRadius: 8,
          padding: "28px 46px 34px",
          boxShadow: "16px 18px 0px rgba(28, 28, 30, 0.88), 0 28px 50px rgba(0, 0, 0, 0.25)",
          transform: `scale(${scale}) rotate(${rotate}deg)`,
          opacity,
          backgroundImage:
            "radial-gradient(rgba(120,96,60,0.08) 1px, transparent 1px)",
          backgroundSize: "18px 18px",
        }}
      >
        {/* Top edition bar */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            borderTop: `4px solid ${THEME.ink}`,
            borderBottom: `2px solid ${THEME.ink}`,
            padding: "6px 4px",
            fontFamily: "Georgia, 'Times New Roman', serif",
            fontSize: 18,
            fontWeight: 700,
            letterSpacing: "0.14em",
            color: THEME.ink,
          }}
        >
          <span>VOL. XII · SPECIAL DISPATCH</span>
          <span>{newspaper.date_line}</span>
          <span>PRICE: 1 SOU</span>
        </div>

        {/* Masthead */}
        <div
          style={{
            textAlign: "center",
            fontFamily: "Georgia, 'Times New Roman', serif",
            fontSize: 54,
            fontWeight: 900,
            letterSpacing: "0.08em",
            color: THEME.ink,
            padding: "10px 0 6px",
            borderBottom: `6px double ${THEME.ink}`,
            textTransform: "uppercase",
          }}
        >
          {newspaper.paper_name ?? "THE HISTORICAL GAZETTE"}
        </div>

        {/* Giant headline */}
        <div
          style={{
            textAlign: "center",
            fontFamily: THEME.fontStamp,
            fontSize: newspaper.headline.length > 30 ? 60 : 72,
            lineHeight: 1.02,
            color: THEME.ink,
            letterSpacing: "0.02em",
            marginTop: 16,
            textTransform: "uppercase",
          }}
        >
          {newspaper.headline}
        </div>
        {newspaper.subheadline && (
          <div
            style={{
              textAlign: "center",
              fontFamily: "Georgia, 'Times New Roman', serif",
              fontStyle: "italic",
              fontSize: 25,
              color: "#4B4338",
              marginTop: 8,
              paddingBottom: 14,
              borderBottom: `3px solid ${THEME.ink}`,
            }}
          >
            {newspaper.subheadline}
          </div>
        )}

        {/* Two-column body + photo */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: newspaper.photo_path ? "1.05fr 0.95fr" : "1fr",
            gap: 34,
            marginTop: 18,
            alignItems: "center",
          }}
        >
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              gap: 12,
              fontFamily: "Georgia, 'Times New Roman', serif",
              fontSize: 23,
              lineHeight: 1.42,
              color: "#2B2620",
              borderRight: newspaper.photo_path ? `2px solid rgba(28,28,30,0.28)` : undefined,
              paddingRight: newspaper.photo_path ? 28 : 0,
            }}
          >
            {(newspaper.body_lines ?? []).map((line, i) => (
              <p key={i} style={{ margin: 0 }}>
                {i === 0 && (
                  <span
                    style={{
                      float: "left",
                      fontSize: 52,
                      lineHeight: 0.85,
                      fontWeight: 900,
                      paddingRight: 8,
                      color: THEME.red,
                    }}
                  >
                    {line.charAt(0)}
                  </span>
                )}
                {i === 0 ? line.slice(1) : line}
              </p>
            ))}
          </div>

          {newspaper.photo_path && (
            <div
              style={{
                border: `4px solid ${THEME.ink}`,
                padding: 8,
                backgroundColor: "#FFFDF8",
                boxShadow: "4px 4px 0px rgba(28,28,30,0.25)",
              }}
            >
              <div style={{ width: "100%", height: 265, overflow: "hidden" }}>
                <Img
                  src={staticFile(newspaper.photo_path)}
                  style={{
                    width: "100%",
                    height: "100%",
                    objectFit: "cover",
                    filter: "sepia(0.32) contrast(1.08) brightness(0.96)",
                  }}
                />
              </div>
              <div
                style={{
                  fontFamily: "Georgia, 'Times New Roman', serif",
                  fontSize: 15,
                  fontStyle: "italic",
                  color: "#4B4338",
                  textAlign: "center",
                  marginTop: 6,
                }}
              >
                Archival illustration · Special correspondent dispatch
              </div>
            </div>
          )}
        </div>

        {/* Angled red rubber stamp */}
        {newspaper.stamp_text && (
          <div
            style={{
              position: "absolute",
              top: 86,
              right: 34,
              opacity: stampOp,
              transform: `scale(${stampScale}) rotate(10deg)`,
              padding: "8px 24px",
              border: `6px solid ${THEME.red}`,
              borderRadius: 10,
              color: THEME.red,
              backgroundColor: "rgba(245, 236, 215, 0.90)",
              fontFamily: THEME.fontStamp,
              fontSize: 42,
              letterSpacing: "0.08em",
              boxShadow: "0 4px 12px rgba(217, 78, 59, 0.22)",
              textTransform: "uppercase",
            }}
          >
            {newspaper.stamp_text}
          </div>
        )}
      </div>
    </div>
  );
};

export const StatCounterLayout: React.FC<{ stats: StatItem[] }> = ({ stats }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const maxVal = Math.max(1, ...stats.map((s) => Math.abs(s.value)));
  const isPair = stats.length === 2;

  return (
    <div
      style={{
        position: "absolute",
        top: 145,
        bottom: 225,
        left: 100,
        right: 100,
        display: "grid",
        gridTemplateColumns: `repeat(${Math.max(1, stats.length)}, 1fr)`,
        gap: isPair ? 76 : 42,
        alignItems: "stretch",
      }}
    >
      {stats.map((st, idx) => {
        const enterF = 4 + idx * 8;
        const lf = frame - enterF;
        const cardSp = spring({
          frame: Math.max(0, lf),
          fps,
          config: { damping: 14, stiffness: 150 },
        });
        const countT = interpolate(lf, [0, 26], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
        // Smooth ease-out cubic roll
        const eased = 1 - Math.pow(1 - countT, 3);
        const currentVal = Math.round(st.value * eased).toLocaleString("en-US");
        const barTarget = Math.max(18, Math.round((Math.abs(st.value) / maxVal) * 100));
        const barWidth = barTarget * eased;
        const color = ACCENT_MAP[st.accent ?? "red"];

        return (
          <div
            key={`${st.label}-${idx}`}
            style={{
              backgroundColor: idx === 0 ? THEME.paperCard : "#FFF6E6",
              border: `5px solid ${THEME.ink}`,
              borderRadius: 26,
              padding: "30px 38px 34px",
              boxShadow: `12px 12px 0px ${color}`,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "space-between",
              opacity: lf >= 0 ? interpolate(lf, [0, 5], [0, 1], { extrapolateRight: "clamp" }) : 0,
              transform: `translate3d(0, ${interpolate(cardSp, [0, 1], [38, 0])}px, 0) scale(${interpolate(cardSp, [0, 1], [0.92, 1])})`,
            }}
          >
            <div
              style={{
                padding: "8px 24px",
                backgroundColor: color,
                color: st.accent === "yellow" ? THEME.ink : THEME.paperCard,
                borderRadius: 999,
                border: `3.5px solid ${THEME.ink}`,
                fontSize: 24,
                fontWeight: 900,
                letterSpacing: "0.09em",
                textTransform: "uppercase",
              }}
            >
              {st.label}
            </div>

            {st.asset_path && (
              <div style={{ width: 225, height: 225, filter: "url(#line-boil)", marginTop: 6 }}>
                <Img
                  src={staticFile(st.asset_path)}
                  style={{ width: "100%", height: "100%", objectFit: "contain" }}
                />
              </div>
            )}

            <div
              style={{
                fontFamily: THEME.fontStamp,
                fontSize: 112,
                lineHeight: 0.98,
                color: THEME.ink,
                letterSpacing: "0.02em",
                textShadow: `5px 5px 0px rgba(28,28,30,0.12)`,
              }}
            >
              {st.prefix ?? ""}
              {currentVal}
              {st.suffix ?? ""}
            </div>

            {/* Proportional animated bar meter */}
            <div style={{ width: "100%", marginTop: 12 }}>
              <div
                style={{
                  width: "100%",
                  height: 26,
                  borderRadius: 999,
                  backgroundColor: "rgba(28,28,30,0.10)",
                  border: `3.5px solid ${THEME.ink}`,
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    width: `${barWidth}%`,
                    height: "100%",
                    backgroundColor: color,
                    borderRadius: 999,
                  }}
                />
              </div>
            </div>

            {st.subtext && (
              <div
                style={{
                  fontFamily: THEME.fontBody,
                  fontSize: 24,
                  fontWeight: 700,
                  color: THEME.inkMuted,
                  marginTop: 12,
                  textAlign: "center",
                }}
              >
                {st.subtext}
              </div>
            )}
          </div>
        );
      })}

      {/* Center VS divider badge for pair comparisons */}
      {isPair && (
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: "50%",
            transform: "translate(-50%, -50%) rotate(-8deg)",
            width: 108,
            height: 108,
            borderRadius: "50%",
            backgroundColor: THEME.red,
            border: `6px solid ${THEME.ink}`,
            boxShadow: `6px 6px 0px ${THEME.ink}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: THEME.fontStamp,
            fontSize: 48,
            color: THEME.paperCard,
            zIndex: 5,
          }}
        >
          VS
        </div>
      )}
    </div>
  );
};
