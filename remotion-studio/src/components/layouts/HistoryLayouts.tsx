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
import {
  DialogueLine,
  DossierConfig,
  MapRouteConfig,
  NewspaperConfig,
  QuoteConfig,
  SceneElement,
  StatItem,
  TimelineMilestone,
} from "../../types";
import { THEME, msToFrame } from "../../theme";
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
            accessoryPath={navLeft.accessory_path}
            enterMs={navLeft.enter_ms}
            sceneStartMs={sceneStartMs}
            animation={navLeft.animation}
            size={300}
            scale={navLeft.scale ?? 1}
            yOffset={navLeft.y_offset ?? 0}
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
            accessoryPath={navRight.accessory_path}
            enterMs={navRight.enter_ms}
            sceneStartMs={sceneStartMs}
            animation={navRight.animation}
            size={300}
            scale={navRight.scale ?? 1}
            yOffset={navRight.y_offset ?? 0}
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
          <span>VOL. XII · ARCHIVE EDITION</span>
          <span>{newspaper.date_line}</span>
          <span>SPECIAL DISPATCH</span>
        </div>

        {/* Masthead */}
        <div
          style={{
            textAlign: "center",
            fontFamily: "Georgia, 'Times New Roman', serif",
            fontSize: (newspaper.paper_name ?? "").length > 20 ? 44 : 54,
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

        {/* Angled red rubber stamp (placed over right archival corner so masthead stays unobstructed) */}
        {newspaper.stamp_text && (
          <div
            style={{
              position: "absolute",
              bottom: 24,
              right: 36,
              opacity: stampOp,
              transform: `scale(${stampScale}) rotate(-8deg)`,
              padding: "8px 24px",
              border: `6px solid ${THEME.red}`,
              borderRadius: 10,
              color: THEME.red,
              backgroundColor: "rgba(245, 236, 215, 0.94)",
              fontFamily: THEME.fontStamp,
              fontSize: 40,
              letterSpacing: "0.08em",
              boxShadow: "0 4px 12px rgba(217, 78, 59, 0.25)",
              textTransform: "uppercase",
              zIndex: 6,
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

// ---------------------------------------------------------------------------
// V2.2 Layout 12: Map Route (Editorial Cartography & Campaign Path)
// ---------------------------------------------------------------------------

export const MapRouteLayout: React.FC<{
  mapRoute: MapRouteConfig;
  elements: SceneElement[];
  sceneStartMs: number;
  isRichBg: boolean;
}> = ({ mapRoute, elements, sceneStartMs, isRichBg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const isBlueprint = mapRoute.theme_tone === "blueprint";
  const stops = mapRoute.stops ?? [];
  const navLeft = elements.find((e) => e.slot === "narrator_left");
  const navRight = elements.find((e) => e.slot === "narrator_right");

  const boardBg = isBlueprint ? "#1C3552" : "#F3E7CC";
  const gridColor = isBlueprint ? "rgba(255,253,248,0.12)" : "rgba(116,88,48,0.14)";
  const borderCol = isBlueprint ? "#FFFDF8" : THEME.ink;
  const routeStroke = isBlueprint ? THEME.yellow : THEME.red;
  const landColor = isBlueprint ? "rgba(255,253,248,0.06)" : "rgba(182,150,98,0.16)";

  // Build SVG polyline path across 1000x500 coordinate system
  const pts = stops.map((s) => ({ x: s.x * 10, y: s.y * 5 }));
  let pathD = "";
  let totalSegLen = 0;
  for (let i = 0; i < pts.length; i++) {
    if (i === 0) {
      pathD = `M ${pts[i].x} ${pts[i].y}`;
    } else {
      const prev = pts[i - 1];
      const cur = pts[i];
      const mx = (prev.x + cur.x) / 2;
      const my = (prev.y + cur.y) / 2 - 28;
      pathD += ` Q ${mx} ${my} ${cur.x} ${cur.y}`;
      totalSegLen += Math.hypot(cur.x - prev.x, cur.y - prev.y) * 1.08;
    }
  }
  const pathLen = Math.max(100, totalSegLen);
  const drawProgress = interpolate(frame, [6, 40], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <>
      <div
        style={{
          position: "absolute",
          top: 126,
          bottom: 205,
          left: navLeft ? 310 : 96,
          right: navRight ? 310 : 96,
        }}
      >
        <div
          style={{
            position: "relative",
            width: "100%",
            height: "100%",
            backgroundColor: boardBg,
            border: `5px solid ${THEME.ink}`,
            borderRadius: 22,
            boxShadow: `12px 12px 0px ${THEME.ink}`,
            overflow: "hidden",
            backgroundImage: `linear-gradient(to right, ${gridColor} 1.5px, transparent 1.5px), linear-gradient(to bottom, ${gridColor} 1.5px, transparent 1.5px)`,
            backgroundSize: "96px 96px",
          }}
        >
          {/* Decorative cartographic landmass silhouettes */}
          <svg
            viewBox="0 0 1000 500"
            preserveAspectRatio="none"
            style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}
          >
            <path
              d="M 40 370 Q 150 280 290 310 T 560 220 T 870 190 L 970 360 Q 760 440 500 410 T 90 450 Z"
              fill={landColor}
              stroke={gridColor}
              strokeWidth="2.5"
              strokeDasharray="8 6"
            />
            <path
              d="M 110 120 Q 260 65 440 110 T 760 85 L 820 155 Q 600 185 380 165 T 95 190 Z"
              fill={landColor}
            />

            {/* Animated campaign route line */}
            {pts.length >= 2 && (
              <>
                <path
                  d={pathD}
                  fill="none"
                  stroke={isBlueprint ? "rgba(255,255,255,0.22)" : "rgba(28,28,30,0.18)"}
                  strokeWidth="10"
                  strokeLinecap="round"
                  strokeDasharray="16 14"
                />
                <path
                  d={pathD}
                  fill="none"
                  stroke={routeStroke}
                  strokeWidth="7"
                  strokeLinecap="round"
                  strokeDasharray={pathLen}
                  strokeDashoffset={pathLen * (1 - drawProgress)}
                />
              </>
            )}
          </svg>

          {/* Inner vintage border */}
          <div
            style={{
              position: "absolute",
              inset: 14,
              border: `2.5px dashed ${isBlueprint ? "rgba(255,253,248,0.28)" : "rgba(28,28,30,0.22)"}`,
              borderRadius: 14,
              pointerEvents: "none",
            }}
          />

          {/* Region ribbon (top-left) */}
          {mapRoute.region_label && (
            <div
              style={{
                position: "absolute",
                top: 24,
                left: 28,
                padding: "8px 22px",
                backgroundColor: isBlueprint ? THEME.yellow : THEME.ink,
                color: isBlueprint ? THEME.ink : THEME.paperCard,
                border: `3.5px solid ${THEME.ink}`,
                borderRadius: 10,
                fontFamily: THEME.fontStamp,
                fontSize: 26,
                letterSpacing: "0.08em",
                boxShadow: `4px 4px 0px ${isBlueprint ? THEME.red : THEME.yellow}`,
                zIndex: 4,
              }}
            >
              {mapRoute.region_label}
            </div>
          )}

          {/* Compass Rose (top-right) */}
          <div
            style={{
              position: "absolute",
              top: 22,
              right: 28,
              width: 78,
              height: 78,
              opacity: 0.82,
              pointerEvents: "none",
            }}
          >
            <svg viewBox="0 0 100 100" width="78" height="78">
              <circle cx="50" cy="50" r="36" fill="none" stroke={borderCol} strokeWidth="3" />
              <polygon points="50,6 59,46 50,52 41,46" fill={THEME.red} stroke={borderCol} strokeWidth="2.5" />
              <polygon points="50,94 59,54 50,48 41,54" fill={borderCol} />
              <polygon points="6,50 46,41 52,50 46,59" fill={borderCol} />
              <polygon points="94,50 54,41 48,50 54,59" fill={borderCol} />
              <circle cx="50" cy="50" r="6" fill={THEME.yellow} stroke={borderCol} strokeWidth="2.5" />
            </svg>
          </div>

          {/* Distance badge (bottom-right) */}
          {mapRoute.distance_label && (
            <div
              style={{
                position: "absolute",
                bottom: 24,
                right: 28,
                padding: "8px 20px",
                backgroundColor: THEME.paperCard,
                color: THEME.ink,
                border: `3.5px solid ${THEME.ink}`,
                borderRadius: 999,
                fontFamily: THEME.fontBody,
                fontSize: 22,
                fontWeight: 900,
                letterSpacing: "0.06em",
                boxShadow: `4px 4px 0px ${THEME.ink}`,
                zIndex: 4,
              }}
            >
              {mapRoute.distance_label}
            </div>
          )}

          {/* Route stop pins & label cards */}
          {stops.map((stop, idx) => {
            const enterF = 6 + idx * 9;
            const lf = frame - enterF;
            const sp = spring({
              frame: Math.max(0, lf),
              fps,
              config: { damping: 12, stiffness: 185, mass: 0.7 },
            });
            const op = lf >= 0 ? interpolate(lf, [0, 5], [0, 1], { extrapolateRight: "clamp" }) : 0;
            const sc = interpolate(sp, [0, 1], [0.3, 1]);
            const hl = Boolean(stop.highlight);
            const labelAbove = stop.y >= 64;

            return (
              <div
                key={`${stop.label}-${idx}`}
                style={{
                  position: "absolute",
                  left: `${stop.x}%`,
                  top: `${stop.y}%`,
                  transform: `translate(-50%, -50%) scale(${sc})`,
                  opacity: op,
                  zIndex: hl ? 6 : 5,
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                }}
              >
                {/* Pin node */}
                <div
                  style={{
                    width: hl ? 34 : 26,
                    height: hl ? 34 : 26,
                    borderRadius: "50%",
                    backgroundColor: hl ? THEME.red : THEME.paperCard,
                    border: `5px solid ${THEME.ink}`,
                    boxShadow: hl
                      ? `0 0 0 8px rgba(242,201,76,0.68), 0 4px 10px rgba(0,0,0,0.3)`
                      : `0 4px 8px rgba(0,0,0,0.22)`,
                  }}
                />
                {/* Callout card */}
                <div
                  style={{
                    position: "absolute",
                    ...(labelAbove ? { bottom: 30 } : { top: 30 }),
                    backgroundColor: hl ? "#FFF6D6" : THEME.paperCard,
                    border: `${hl ? 4.5 : 3.5}px solid ${hl ? THEME.red : THEME.ink}`,
                    borderRadius: 14,
                    padding: "10px 18px",
                    boxShadow: `5px 5px 0px ${hl ? THEME.red : THEME.ink}`,
                    whiteSpace: "nowrap",
                    textAlign: "center",
                  }}
                >
                  <div
                    style={{
                      fontFamily: THEME.fontBody,
                      fontSize: 24,
                      fontWeight: 900,
                      color: THEME.ink,
                      lineHeight: 1.15,
                    }}
                  >
                    {stop.label}
                  </div>
                  {stop.sublabel && (
                    <div
                      style={{
                        fontFamily: THEME.fontBody,
                        fontSize: 17,
                        fontWeight: 700,
                        color: THEME.inkMuted,
                        marginTop: 4,
                      }}
                    >
                      {stop.sublabel}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {navLeft && navLeft.asset_path && (
        <div style={{ position: "absolute", left: 32, bottom: 185, zIndex: 8 }}>
          <AnimatedAsset
            assetPath={navLeft.asset_path}
            accessoryPath={navLeft.accessory_path}
            enterMs={navLeft.enter_ms}
            sceneStartMs={sceneStartMs}
            animation={navLeft.animation}
            size={280}
            scale={navLeft.scale ?? 1}
            yOffset={navLeft.y_offset ?? 0}
            flipX={navLeft.flip_x ?? false}
            lineBoil={navLeft.line_boil ?? true}
            stickerOutline={isRichBg}
            sfxPath={navLeft.sfx_path}
          />
        </div>
      )}
      {navRight && navRight.asset_path && (
        <div style={{ position: "absolute", right: 32, bottom: 185, zIndex: 8 }}>
          <AnimatedAsset
            assetPath={navRight.asset_path}
            accessoryPath={navRight.accessory_path}
            enterMs={navRight.enter_ms}
            sceneStartMs={sceneStartMs}
            animation={navRight.animation}
            size={280}
            scale={navRight.scale ?? 1}
            yOffset={navRight.y_offset ?? 0}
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

// ---------------------------------------------------------------------------
// V2.2 Layout 13: Dialogue Bubbles (Comic Historical Banter)
// ---------------------------------------------------------------------------

export const DialogueBubblesLayout: React.FC<{
  dialogue: DialogueLine[];
  elements: SceneElement[];
  sceneStartMs: number;
  isRichBg: boolean;
}> = ({ dialogue, elements, sceneStartMs, isRichBg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const leftChar = elements.find((e) => e.slot === "left" || e.slot === "narrator_left");
  const rightChar = elements.find((e) => e.slot === "right" || e.slot === "narrator_right");

  return (
    <>
      {leftChar && leftChar.asset_path && (
        <div style={{ position: "absolute", left: 56, bottom: 190, zIndex: 4 }}>
          <AnimatedAsset
            assetPath={leftChar.asset_path}
            accessoryPath={leftChar.accessory_path}
            enterMs={leftChar.enter_ms}
            sceneStartMs={sceneStartMs}
            animation={leftChar.animation}
            size={360}
            scale={leftChar.scale ?? 1}
            yOffset={leftChar.y_offset ?? 0}
            flipX={leftChar.flip_x ?? false}
            lineBoil={leftChar.line_boil ?? true}
            stickerOutline={isRichBg || Boolean(leftChar.sticker_outline)}
            sfxPath={leftChar.sfx_path}
            label={leftChar.label}
          />
        </div>
      )}

      {rightChar && rightChar.asset_path && (
        <div style={{ position: "absolute", right: 56, bottom: 190, zIndex: 4 }}>
          <AnimatedAsset
            assetPath={rightChar.asset_path}
            accessoryPath={rightChar.accessory_path}
            enterMs={rightChar.enter_ms}
            sceneStartMs={sceneStartMs}
            animation={rightChar.animation}
            size={360}
            scale={rightChar.scale ?? 1}
            yOffset={rightChar.y_offset ?? 0}
            flipX={rightChar.flip_x ?? false}
            lineBoil={rightChar.line_boil ?? true}
            stickerOutline={isRichBg || Boolean(rightChar.sticker_outline)}
            sfxPath={rightChar.sfx_path}
            label={rightChar.label}
          />
        </div>
      )}

      {/* Center speech bubbles stack */}
      <div
        style={{
          position: "absolute",
          top: 122,
          bottom: 205,
          left: 420,
          right: 420,
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          gap: 24,
          zIndex: 5,
        }}
      >
        {dialogue.map((line, idx) => {
          const enterF = Math.max(0, msToFrame(line.enter_ms - sceneStartMs, fps));
          const lf = frame - enterF;
          const sp = spring({
            frame: Math.max(0, lf),
            fps,
            config: { damping: 12, stiffness: 180, mass: 0.75 },
          });
          const visible = lf >= 0;
          const op = visible ? interpolate(lf, [0, 4], [0, 1], { extrapolateRight: "clamp" }) : 0;
          const sc = interpolate(sp, [0, 1], [0.65, 1]);
          const isLeft = line.speaker === "left";
          const tone = line.tone ?? "normal";

          let bg: string = THEME.paperCard;
          let borderStyle = `4.5px solid ${THEME.ink}`;
          let shadow = `8px 8px 0px ${THEME.ink}`;
          let textColor: string = THEME.ink;
          let extraRot = 0;

          if (tone === "shout") {
            bg = "#FFF0EC";
            borderStyle = `5px solid ${THEME.red}`;
            shadow = `8px 8px 0px ${THEME.red}`;
            textColor = THEME.red;
            extraRot = isLeft ? -1.2 : 1.2;
          } else if (tone === "sarcastic") {
            bg = "#FFF6D1";
            shadow = `8px 8px 0px ${THEME.blue}`;
            extraRot = isLeft ? 0.8 : -0.8;
          } else if (tone === "whisper") {
            bg = THEME.paper;
            borderStyle = `3.5px dashed ${THEME.inkMuted}`;
            shadow = `5px 5px 0px rgba(28,28,30,0.22)`;
            textColor = THEME.inkMuted;
          }

          return (
            <React.Fragment key={`${line.speaker}-${idx}`}>
              {line.sfx_path && (
                <Sequence from={enterF} layout="none">
                  <Audio src={staticFile(line.sfx_path)} volume={0.18} />
                </Sequence>
              )}
              <div
                style={{
                  alignSelf: isLeft ? "flex-start" : "flex-end",
                  maxWidth: "82%",
                  position: "relative",
                  opacity: op,
                  transform: `scale(${sc}) rotate(${extraRot}deg)`,
                  transformOrigin: isLeft ? "0% 60%" : "100% 60%",
                }}
              >
                {line.speaker_name && (
                  <div
                    style={{
                      display: "inline-block",
                      marginBottom: -10,
                      marginLeft: isLeft ? 18 : undefined,
                      marginRight: !isLeft ? 18 : undefined,
                      float: isLeft ? "left" : "right",
                      position: "relative",
                      zIndex: 2,
                      padding: "4px 16px",
                      backgroundColor: isLeft ? THEME.blue : THEME.red,
                      color: THEME.paperCard,
                      border: `3px solid ${THEME.ink}`,
                      borderRadius: 999,
                      fontFamily: THEME.fontBody,
                      fontSize: 18,
                      fontWeight: 900,
                      letterSpacing: "0.08em",
                    }}
                  >
                    {line.speaker_name}
                  </div>
                )}
                <div style={{ clear: "both" }} />
                <div
                  style={{
                    position: "relative",
                    backgroundColor: bg,
                    border: borderStyle,
                    borderRadius: 24,
                    padding: "22px 30px",
                    boxShadow: shadow,
                    fontFamily: tone === "shout" ? THEME.fontStamp : THEME.fontBody,
                    fontSize: tone === "shout" ? 36 : 31,
                    fontWeight: tone === "whisper" ? 700 : 800,
                    fontStyle: tone === "whisper" ? "italic" : "normal",
                    lineHeight: 1.24,
                    letterSpacing: tone === "shout" ? "0.03em" : "0.01em",
                    color: textColor,
                  }}
                >
                  {line.text}
                  {/* Comic pointer triangle */}
                  <div
                    style={{
                      position: "absolute",
                      bottom: 22,
                      ...(isLeft ? { left: -16 } : { right: -16 }),
                      width: 24,
                      height: 24,
                      backgroundColor: bg,
                      borderLeft: isLeft ? borderStyle : undefined,
                      borderBottom: isLeft ? borderStyle : undefined,
                      borderRight: !isLeft ? borderStyle : undefined,
                      borderTop: !isLeft ? borderStyle : undefined,
                      transform: "rotate(45deg)",
                    }}
                  />
                </div>
              </div>
            </React.Fragment>
          );
        })}
      </div>
    </>
  );
};

// ---------------------------------------------------------------------------
// V2.2 Layout 14: Character Dossier (Archival Profile Card)
// ---------------------------------------------------------------------------

export const CharacterDossierLayout: React.FC<{ dossier: DossierConfig }> = ({
  dossier,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardSp = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 145, mass: 0.85 },
  });
  const cardTy = interpolate(cardSp, [0, 1], [44, 0]);
  const cardOp = interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" });

  const stampF = frame - 18;
  const stampSp = spring({
    frame: Math.max(0, stampF),
    fps,
    config: { damping: 10, stiffness: 230, mass: 0.65 },
  });
  const stampScale = interpolate(stampSp, [0, 1], [2.0, 1.0]);
  const stampOp = stampF >= 0 ? interpolate(stampF, [0, 3], [0, 1], { extrapolateRight: "clamp" }) : 0;

  const isSvgPortrait = Boolean(dossier.portrait_path?.toLowerCase().endsWith(".svg"));

  return (
    <div
      style={{
        position: "absolute",
        top: 112,
        bottom: 192,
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
          width: 1440,
          opacity: cardOp,
          transform: `translate3d(0, ${cardTy}px, 0)`,
        }}
      >
        {/* Manila folder tab */}
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 12,
            marginLeft: 34,
            marginBottom: -5,
            padding: "10px 28px 14px",
            backgroundColor: "#EFE2C4",
            border: `5px solid ${THEME.ink}`,
            borderBottom: "none",
            borderTopLeftRadius: 16,
            borderTopRightRadius: 16,
            fontFamily: THEME.fontBody,
            fontSize: 21,
            fontWeight: 900,
            letterSpacing: "0.12em",
            color: THEME.ink,
          }}
        >
          <span
            style={{
              width: 12,
              height: 12,
              borderRadius: "50%",
              backgroundColor: THEME.red,
              display: "inline-block",
            }}
          />
          {dossier.header_tag ?? "HISTORICAL DOSSIER"}
        </div>

        {/* Main folder sheet */}
        <div
          style={{
            position: "relative",
            backgroundColor: "#F7EFE0",
            border: `5px solid ${THEME.ink}`,
            borderRadius: 20,
            padding: "34px 44px 36px",
            boxShadow: `14px 14px 0px ${THEME.ink}`,
            display: "grid",
            gridTemplateColumns: "380px 1fr",
            gap: 44,
            alignItems: "center",
          }}
        >
          {/* Left archival polaroid portrait */}
          <div
            style={{
              backgroundColor: THEME.paperCard,
              border: `4.5px solid ${THEME.ink}`,
              borderRadius: 12,
              padding: "18px 18px 22px",
              boxShadow: "8px 8px 0px rgba(28,28,30,0.22)",
              transform: "rotate(-2deg)",
              position: "relative",
            }}
          >
            {/* Tape strip */}
            <div
              style={{
                position: "absolute",
                top: -16,
                left: "50%",
                transform: "translateX(-50%) rotate(2deg)",
                width: 120,
                height: 28,
                backgroundColor: "rgba(242, 201, 76, 0.72)",
                border: "2px solid rgba(28,28,30,0.22)",
              }}
            />
            <div
              style={{
                width: "100%",
                height: 330,
                backgroundColor: "#EFE6D5",
                border: `3px solid ${THEME.ink}`,
                borderRadius: 8,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                overflow: "hidden",
              }}
            >
              {dossier.portrait_path && (
                <div
                  style={{
                    width: "100%",
                    height: "100%",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    filter: isSvgPortrait ? "url(#line-boil)" : "sepia(0.28) contrast(1.06)",
                  }}
                >
                  <Img
                    src={staticFile(dossier.portrait_path)}
                    style={{
                      width: isSvgPortrait ? "88%" : "100%",
                      height: isSvgPortrait ? "88%" : "100%",
                      objectFit: isSvgPortrait ? "contain" : "cover",
                    }}
                  />
                </div>
              )}
            </div>
            {dossier.era && (
              <div
                style={{
                  marginTop: 14,
                  textAlign: "center",
                  fontFamily: THEME.fontHand,
                  fontSize: 25,
                  fontWeight: 700,
                  color: THEME.ink,
                }}
              >
                {dossier.era}
              </div>
            )}
          </div>

          {/* Right dossier bio + facts */}
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div>
              <div
                style={{
                  fontFamily: THEME.fontStamp,
                  fontSize: 64,
                  lineHeight: 1.0,
                  color: THEME.ink,
                  letterSpacing: "0.02em",
                  textTransform: "uppercase",
                }}
              >
                {dossier.name}
              </div>
              <div
                style={{
                  display: "inline-block",
                  marginTop: 10,
                  padding: "6px 18px",
                  backgroundColor: THEME.blue,
                  color: THEME.paperCard,
                  border: `3px solid ${THEME.ink}`,
                  borderRadius: 8,
                  fontFamily: THEME.fontBody,
                  fontSize: 22,
                  fontWeight: 800,
                  letterSpacing: "0.04em",
                }}
              >
                {dossier.role}
              </div>
            </div>

            <div style={{ height: 3, backgroundColor: "rgba(28,28,30,0.22)", borderRadius: 2 }} />

            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
              {dossier.facts.map((fact, idx) => {
                const lf = frame - (6 + idx * 5);
                const sp = spring({
                  frame: Math.max(0, lf),
                  fps,
                  config: { damping: 14, stiffness: 180 },
                });
                const op = lf >= 0 ? interpolate(lf, [0, 4], [0, 1], { extrapolateRight: "clamp" }) : 0;
                const tx = interpolate(sp, [0, 1], [32, 0]);
                const hl = Boolean(fact.highlight);

                return (
                  <div
                    key={`${fact.key}-${idx}`}
                    style={{
                      display: "grid",
                      gridTemplateColumns: "210px 1fr",
                      gap: 16,
                      alignItems: "center",
                      backgroundColor: hl ? "#FFF3CE" : THEME.paperCard,
                      border: `3.5px solid ${hl ? THEME.red : THEME.ink}`,
                      borderRadius: 12,
                      padding: "12px 18px",
                      opacity: op,
                      transform: `translate3d(${tx}px, 0, 0)`,
                    }}
                  >
                    <div
                      style={{
                        fontFamily: THEME.fontBody,
                        fontSize: 20,
                        fontWeight: 900,
                        letterSpacing: "0.07em",
                        color: hl ? THEME.red : THEME.blue,
                        textTransform: "uppercase",
                      }}
                    >
                      {fact.key}
                    </div>
                    <div
                      style={{
                        fontFamily: THEME.fontBody,
                        fontSize: 25,
                        fontWeight: 800,
                        color: THEME.ink,
                        lineHeight: 1.2,
                      }}
                    >
                      {fact.value}
                    </div>
                  </div>
                );
              })}
            </div>

            {dossier.verdict && (
              <div
                style={{
                  marginTop: 4,
                  padding: "10px 20px",
                  backgroundColor: THEME.yellow,
                  border: `3.5px solid ${THEME.ink}`,
                  borderRadius: 10,
                  boxShadow: `4px 4px 0px ${THEME.ink}`,
                  fontFamily: THEME.fontBody,
                  fontSize: 23,
                  fontWeight: 900,
                  color: THEME.ink,
                }}
              >
                VERDICT: {dossier.verdict}
              </div>
            )}
          </div>

          {/* Slammed rubber stamp */}
          {dossier.stamp_text && (
            <div
              style={{
                position: "absolute",
                top: 26,
                right: 34,
                opacity: stampOp,
                transform: `scale(${stampScale}) rotate(10deg)`,
                padding: "8px 24px",
                border: `6px solid ${THEME.red}`,
                borderRadius: 10,
                backgroundColor: "rgba(247, 239, 224, 0.92)",
                color: THEME.red,
                fontFamily: THEME.fontStamp,
                fontSize: 40,
                letterSpacing: "0.08em",
                textTransform: "uppercase",
              }}
            >
              {dossier.stamp_text}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------------------
// V2.2 Layout 15: Quote Card (Primary Source Pull-Quote Slate)
// ---------------------------------------------------------------------------

export const QuoteCardLayout: React.FC<{ quote: QuoteConfig }> = ({ quote }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardSp = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 145, mass: 0.85 },
  });
  const scale = interpolate(cardSp, [0, 1], [0.9, 1]);
  const ty = interpolate(cardSp, [0, 1], [32, 0]);
  const op = interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" });

  const accentColor = ACCENT_MAP[quote.accent ?? "red"];
  const hlSet = new Set(
    (quote.highlight_words ?? []).map((w) => w.replace(/[^\w]/g, "").toLowerCase())
  );
  const words = quote.quote_text.split(/\s+/).filter(Boolean);
  const fontSize = quote.quote_text.length > 130 ? 40 : quote.quote_text.length > 85 ? 46 : 54;
  const isSvgPortrait = Boolean(quote.portrait_path?.toLowerCase().endsWith(".svg"));

  return (
    <div
      style={{
        position: "absolute",
        top: 128,
        bottom: 205,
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
          width: 1380,
          backgroundColor: THEME.paperCard,
          border: `5px solid ${THEME.ink}`,
          borderLeft: `22px solid ${accentColor}`,
          borderRadius: 24,
          padding: "46px 64px 40px 72px",
          boxShadow: `14px 14px 0px ${THEME.ink}`,
          opacity: op,
          transform: `translate3d(0, ${ty}px, 0) scale(${scale})`,
        }}
      >
        {/* Decorative oversized opening quote mark */}
        <div
          style={{
            position: "absolute",
            top: 6,
            left: 28,
            fontFamily: "Georgia, 'Times New Roman', serif",
            fontSize: 150,
            lineHeight: 1,
            color: accentColor,
            opacity: 0.24,
            pointerEvents: "none",
          }}
        >
          “
        </div>

        {/* Quote body with highlighted keywords */}
        <div
          style={{
            position: "relative",
            zIndex: 2,
            fontFamily: "Georgia, 'Times New Roman', serif",
            fontSize,
            fontWeight: 700,
            lineHeight: 1.32,
            color: THEME.ink,
            display: "flex",
            flexWrap: "wrap",
            gap: "8px 13px",
          }}
        >
          {words.map((w, idx) => {
            const norm = w.replace(/[^\w]/g, "").toLowerCase();
            const isHl = norm.length > 0 && hlSet.has(norm);
            const hlSweep = interpolate(frame - 10, [0, 12], [0, 100], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            return (
              <span
                key={`${w}-${idx}`}
                style={{
                  position: "relative",
                  display: "inline-block",
                  padding: isHl ? "0 8px" : 0,
                }}
              >
                {isHl && (
                  <span
                    style={{
                      position: "absolute",
                      left: 0,
                      right: 0,
                      bottom: 4,
                      top: 6,
                      backgroundColor: THEME.yellow,
                      borderRadius: 6,
                      zIndex: -1,
                      clipPath: `inset(0% ${100 - hlSweep}% 0% 0%)`,
                    }}
                  />
                )}
                {w}
              </span>
            );
          })}
        </div>

        {/* Attribution footer */}
        <div
          style={{
            marginTop: 34,
            paddingTop: 22,
            borderTop: `3px dashed ${THEME.paperBorder}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 24,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
            {quote.portrait_path && (
              <div
                style={{
                  width: 86,
                  height: 86,
                  borderRadius: "50%",
                  backgroundColor: THEME.paper,
                  border: `4px solid ${THEME.ink}`,
                  overflow: "hidden",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  flexShrink: 0,
                }}
              >
                <Img
                  src={staticFile(quote.portrait_path)}
                  style={{
                    width: isSvgPortrait ? "92%" : "100%",
                    height: isSvgPortrait ? "92%" : "100%",
                    objectFit: isSvgPortrait ? "contain" : "cover",
                  }}
                />
              </div>
            )}
            <div>
              <div
                style={{
                  fontFamily: THEME.fontBody,
                  fontSize: 30,
                  fontWeight: 900,
                  color: THEME.ink,
                }}
              >
                — {quote.attribution}
              </div>
              {quote.source_context && (
                <div
                  style={{
                    fontFamily: "Georgia, 'Times New Roman', serif",
                    fontStyle: "italic",
                    fontSize: 22,
                    color: THEME.inkMuted,
                    marginTop: 4,
                  }}
                >
                  {quote.source_context}
                </div>
              )}
            </div>
          </div>

          <div
            style={{
              padding: "8px 20px",
              backgroundColor: accentColor,
              color: quote.accent === "yellow" ? THEME.ink : THEME.paperCard,
              border: `3.5px solid ${THEME.ink}`,
              borderRadius: 999,
              fontFamily: THEME.fontBody,
              fontSize: 19,
              fontWeight: 900,
              letterSpacing: "0.09em",
              textTransform: "uppercase",
              whiteSpace: "nowrap",
            }}
          >
            PRIMARY SOURCE
          </div>
        </div>
      </div>
    </div>
  );
};
