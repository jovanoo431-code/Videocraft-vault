import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ComicCardSpec } from '../types';

const renderTechIconSvg = (icon: ComicCardSpec['icon'], accent: string) => {
  if (icon === 'none') return null;
  if (icon === 'bolt') {
    return (
      <svg width={210} height={210} viewBox="0 0 120 120">
        <circle cx={60} cy={60} r={52} fill="#0B1222" stroke="#EF4444" strokeWidth={4} />
        <polygon
          points="66,18 32,64 58,64 48,104 88,54 62,54"
          fill={accent}
          stroke="#FFFFFF"
          strokeWidth={2.5}
          strokeLinejoin="round"
        />
      </svg>
    );
  }
  if (icon === 'money') {
    return (
      <svg width={210} height={210} viewBox="0 0 120 120">
        <circle cx={60} cy={60} r={52} fill="#0B1222" stroke="#EF4444" strokeWidth={4} />
        <text
          x={60}
          y={79}
          textAnchor="middle"
          fontFamily="Arial Black, Impact, sans-serif"
          fontWeight={900}
          fontSize={58}
          fill={accent}
        >
          $
        </text>
      </svg>
    );
  }
  if (icon === 'lock') {
    return (
      <svg width={210} height={210} viewBox="0 0 120 120">
        <circle cx={60} cy={60} r={52} fill="#0B1222" stroke="#EF4444" strokeWidth={4} />
        <path
          d="M42 54 V42 C42 29 78 29 78 42 V54"
          fill="none"
          stroke="#FFFFFF"
          strokeWidth={7}
          strokeLinecap="round"
        />
        <rect x={32} y={52} width={56} height={40} rx={8} fill={accent} />
        <circle cx={60} cy={72} r={6} fill="#070B14" />
      </svg>
    );
  }
  if (icon === 'chart') {
    return (
      <svg width={210} height={210} viewBox="0 0 120 120">
        <rect x={12} y={12} width={96} height={96} rx={18} fill="#0B1222" stroke="#EF4444" strokeWidth={4} />
        <polyline
          points="24,36 48,54 66,46 94,86"
          fill="none"
          stroke="#EF4444"
          strokeWidth={8}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <circle cx={94} cy={86} r={6} fill={accent} />
      </svg>
    );
  }
  if (icon === 'skull') {
    return (
      <svg width={210} height={210} viewBox="0 0 120 120">
        <circle cx={60} cy={60} r={52} fill="#0B1222" stroke="#EF4444" strokeWidth={4} />
        <polygon points="60,22 96,86 24,86" fill="none" stroke={accent} strokeWidth={6} strokeLinejoin="round" />
        <line x1={60} y1={44} x2={60} y2={66} stroke="#FFFFFF" strokeWidth={6} strokeLinecap="round" />
        <circle cx={60} cy={76} r={4} fill="#FFFFFF" />
      </svg>
    );
  }
  return (
    <svg width={210} height={210} viewBox="0 0 120 120">
      <circle cx={60} cy={60} r={52} fill="#0B1222" stroke="#EF4444" strokeWidth={4} />
      <circle cx={60} cy={60} r={34} fill="none" stroke="#38BDF8" strokeWidth={3} strokeDasharray="8 6" />
      <polygon points="60,26 92,84 28,84" fill="none" stroke={accent} strokeWidth={5} strokeLinejoin="round" />
      <circle cx={60} cy={64} r={5} fill="#EF4444" />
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
  const relF = Math.max(0, frame - stF);

  const punch = spring({
    frame: relF,
    fps,
    config: { damping: 14, stiffness: 340, mass: 0.65 },
  });
  const cardScale = interpolate(punch, [0, 1], [0.90, 1.0]);
  const flashOpacity = interpolate(relF, [0, 3], [0.42, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const burstScale = interpolate(punch, [0, 1], [0.75, 1.05]);

  const goldAccent = '#FACC15';
  const crimson = '#EF4444';

  const gridLinesX = [180, 360, 540, 720, 900];
  const gridLinesY = [240, 480, 720, 960, 1200, 1440, 1680];

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        width: 1080,
        height: 1920,
        backgroundColor: '#070B14',
        overflow: 'hidden',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      {/* Subtle precision tech grid + controlled radial burst (FailState Dark Tech aesthetic) */}
      <svg
        width={1080}
        height={1920}
        viewBox="0 0 1080 1920"
        style={{
          position: 'absolute',
          inset: 0,
          transform: `scale(${burstScale.toFixed(4)})`,
          transformOrigin: '540px 840px',
        }}
      >
        <defs>
          <radialGradient id="fsCrimsonGlow" cx="50%" cy="44%" r="54%">
            <stop offset="0%" stopColor="#EF4444" stopOpacity={0.34} />
            <stop offset="48%" stopColor="#0F2A4A" stopOpacity={0.22} />
            <stop offset="100%" stopColor="#070B14" stopOpacity={0} />
          </radialGradient>
        </defs>
        <rect x={0} y={0} width={1080} height={1920} fill="url(#fsCrimsonGlow)" />
        {gridLinesX.map((gx) => (
          <line key={`gx-${gx}`} x1={gx} y1={0} x2={gx} y2={1920} stroke="#38BDF8" strokeOpacity={0.09} strokeWidth={1.5} />
        ))}
        {gridLinesY.map((gy) => (
          <line key={`gy-${gy}`} x1={0} y1={gy} x2={1080} y2={gy} stroke="#38BDF8" strokeOpacity={0.09} strokeWidth={1.5} />
        ))}
        <circle cx={540} cy={840} r={340} fill="none" stroke="#EF4444" strokeOpacity={0.26} strokeWidth={2.5} />
        <circle cx={540} cy={840} r={470} fill="none" stroke="#38BDF8" strokeOpacity={0.14} strokeWidth={2} strokeDasharray="14 10" />
      </svg>

      {/* Sleek obsidian tech frame + gold corner brackets */}
      <div
        style={{
          position: 'absolute',
          inset: 34,
          border: '4px solid rgba(239, 68, 68, 0.72)',
          borderRadius: 24,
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
          paddingLeft: 84,
          paddingRight: 84,
          marginTop: -110,
          transform: `scale(${cardScale.toFixed(4)})`,
          textAlign: 'center',
        }}
      >
        <div
          style={{
            marginBottom: 34,
            filter: 'drop-shadow(0px 12px 18px rgba(0, 0, 0, 0.75))',
          }}
        >
          {renderTechIconSvg(active.icon || 'bolt', goldAccent)}
        </div>

        <div
          style={{
            fontFamily: '"Arial Black", "Impact", "Inter", sans-serif',
            fontSize: 98,
            fontWeight: 900,
            lineHeight: 0.98,
            letterSpacing: '-0.02em',
            color: '#FFFFFF',
            WebkitTextStroke: '10px #070B14',
            paintOrder: 'stroke fill',
            textShadow: '0 8px 24px rgba(0, 0, 0, 0.85)',
          }}
        >
          {active.headline.toUpperCase()}
        </div>

        <div
          style={{
            width: 240,
            height: 6,
            borderRadius: 3,
            backgroundColor: crimson,
            marginTop: 26,
            marginBottom: 24,
          }}
        />

        {active.subline ? (
          <div
            style={{
              backgroundColor: '#0F172A',
              border: '3px solid #FACC15',
              color: goldAccent,
              padding: '14px 36px',
              borderRadius: 12,
              fontFamily: '"Arial Black", "Impact", "Inter", sans-serif',
              fontSize: 40,
              fontWeight: 900,
              letterSpacing: '0.04em',
              boxShadow: '0 10px 24px rgba(0, 0, 0, 0.55)',
            }}
          >
            {active.subline.toUpperCase()}
          </div>
        ) : null}
      </div>

      {/* 3-frame kinetic entry flash */}
      {flashOpacity > 0 ? (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundColor: '#FFFFFF',
            opacity: flashOpacity,
            pointerEvents: 'none',
          }}
        />
      ) : null}
    </div>
  );
};
