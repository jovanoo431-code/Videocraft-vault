import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ComicCardSpec } from '../types';

const renderIconSvg = (icon: ComicCardSpec['icon'], accent: string) => {
  if (icon === 'none') return null;
  if (icon === 'bolt') {
    return (
      <svg width={260} height={260} viewBox="0 0 120 120">
        <polygon
          points="68,6 22,66 56,66 44,114 98,50 64,50"
          fill={accent}
          stroke="#000000"
          strokeWidth={7}
          strokeLinejoin="round"
        />
      </svg>
    );
  }
  if (icon === 'money') {
    return (
      <svg width={260} height={260} viewBox="0 0 120 120">
        <circle cx={60} cy={60} r={48} fill={accent} stroke="#000000" strokeWidth={7} />
        <text
          x={60}
          y={78}
          textAnchor="middle"
          fontFamily="Arial Black, Impact, sans-serif"
          fontWeight={900}
          fontSize={58}
          fill="#000000"
        >
          $
        </text>
      </svg>
    );
  }
  if (icon === 'lock') {
    return (
      <svg width={250} height={250} viewBox="0 0 120 120">
        <path
          d="M36 52 V36 C36 20 84 20 84 36 V52"
          fill="none"
          stroke="#000000"
          strokeWidth={11}
          strokeLinecap="round"
        />
        <rect x={24} y={50} width={72} height={54} rx={12} fill={accent} stroke="#000000" strokeWidth={7} />
        <circle cx={60} cy={75} r={8} fill="#000000" />
      </svg>
    );
  }
  if (icon === 'chart') {
    return (
      <svg width={260} height={260} viewBox="0 0 120 120">
        <rect x={14} y={14} width={92} height={92} rx={16} fill="#111827" stroke="#000000" strokeWidth={7} />
        <polyline
          points="26,86 48,62 68,72 94,32"
          fill="none"
          stroke={accent}
          strokeWidth={9}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    );
  }
  // Default: dramatic hooded mystery silhouette
  return (
    <svg width={280} height={280} viewBox="0 0 140 140">
      <path
        d="M70 12 C42 12 28 38 24 72 L16 126 L124 126 L116 72 C112 38 98 12 70 12 Z"
        fill="#111827"
        stroke="#000000"
        strokeWidth={7}
        strokeLinejoin="round"
      />
      <ellipse cx={70} cy={62} rx={24} ry={28} fill="#05070B" stroke="#000000" strokeWidth={4} />
      <ellipse cx={60} cy={60} rx={5} ry={3.5} fill={accent} />
      <ellipse cx={80} cy={60} rx={5} ry={3.5} fill={accent} />
    </svg>
  );
};

export const ComicImpactCard: React.FC<{ cards?: ComicCardSpec[] }> = ({ cards = [] }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!cards.length) return null;

  const sec = frame / fps;
  const active = cards.find((c) => sec >= c.start_s && sec < c.end_s);
  if (!active) return null;

  const stF = Math.round(active.start_s * fps);
  const enF = Math.max(stF + 2, Math.round(active.end_s * fps));
  const relF = Math.max(0, frame - stF);

  const punch = spring({
    frame: relF,
    fps,
    config: { damping: 14, stiffness: 320, mass: 0.7 },
  });
  const cardScale = interpolate(punch, [0, 1], [0.88, 1.0]);
  const rayDeg = interpolate(frame, [stF, enF], [0, 18]);

  const bg1 = active.bg_primary || '#F97316';
  const bg2 = active.bg_secondary || '#FACC15';
  const accent = active.accent_color || '#FEF08A';

  // Build 14 alternating comic sunburst wedges around (540, 820)
  const cx = 540;
  const cy = 820;
  const rad = 1600;
  const wedges = Array.from({ length: 14 }, (_, idx) => {
    const a0 = (idx * 2 * Math.PI) / 14;
    const a1 = ((idx * 2 + 1) * Math.PI) / 14;
    const x1 = cx + rad * Math.cos(a0);
    const y1 = cy + rad * Math.sin(a0);
    const x2 = cx + rad * Math.cos(a1);
    const y2 = cy + rad * Math.sin(a1);
    return `${cx},${cy} ${x1.toFixed(1)},${y1.toFixed(1)} ${x2.toFixed(1)},${y2.toFixed(1)}`;
  });

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        width: 1080,
        height: 1920,
        backgroundColor: bg1,
        overflow: 'hidden',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <svg
        width={1080}
        height={1920}
        viewBox="0 0 1080 1920"
        style={{
          position: 'absolute',
          inset: 0,
          transform: `rotate(${rayDeg.toFixed(2)}deg)`,
          transformOrigin: '540px 820px',
        }}
      >
        {wedges.map((pts, i) => (
          <polygon key={`ray-${i}`} points={pts} fill={bg2} opacity={0.92} />
        ))}
      </svg>

      {/* Dark ink comic border frame */}
      <div
        style={{
          position: 'absolute',
          inset: 28,
          border: '14px solid #000000',
          borderRadius: 28,
          pointerEvents: 'none',
        }}
      />

      <div
        style={{
          position: 'relative',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          paddingLeft: 80,
          paddingRight: 80,
          marginTop: -120,
          transform: `scale(${cardScale.toFixed(4)})`,
          textAlign: 'center',
        }}
      >
        <div
          style={{
            marginBottom: 24,
            filter: 'drop-shadow(0px 10px 0px #000000)',
          }}
        >
          {renderIconSvg(active.icon || 'hooded', accent)}
        </div>

        <div
          style={{
            fontFamily: '"Arial Black", "Impact", "Inter", sans-serif',
            fontSize: 104,
            fontWeight: 900,
            lineHeight: 0.98,
            letterSpacing: '-0.02em',
            color: '#FFFFFF',
            WebkitTextStroke: '18px #000000',
            paintOrder: 'stroke fill',
            textShadow: '0 8px 0 #000000',
          }}
        >
          {active.headline.toUpperCase()}
        </div>

        {active.subline ? (
          <div
            style={{
              marginTop: 26,
              backgroundColor: '#000000',
              color: bg2,
              padding: '12px 32px',
              borderRadius: 16,
              fontFamily: '"Arial Black", "Impact", "Inter", sans-serif',
              fontSize: 42,
              fontWeight: 900,
              letterSpacing: '0.02em',
              boxShadow: '0 8px 0 rgba(0, 0, 0, 0.45)',
            }}
          >
            {active.subline.toUpperCase()}
          </div>
        ) : null}
      </div>
    </div>
  );
};
