import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { BannerSpec, StyleConfig } from '../types';

const EDITORIAL_BEZIER = Easing.bezier(0.16, 1, 0.3, 1);

const hexToRgba = (hex: string, alpha: number): string => {
  const clean = hex.replace('#', '').trim();
  if (clean.length !== 6) return `rgba(15, 18, 24, ${alpha})`;
  const r = parseInt(clean.slice(0, 2), 16);
  const g = parseInt(clean.slice(2, 4), 16);
  const b = parseInt(clean.slice(4, 6), 16);
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
};

const BannerStrokeLine: React.FC<{
  text: string;
  color: string;
  strokeColor: string;
  fontFamily: string;
  fontSize: number;
  strokeWidth: number;
  svgWidth: number;
}> = ({ text, color, strokeColor, fontFamily, fontSize, strokeWidth, svgWidth }) => {
  const svgHeight = Math.ceil(fontSize * 1.42);
  const cy = Math.round(fontSize * 1.03);
  return (
    <svg
      width={svgWidth}
      height={svgHeight}
      viewBox={`0 0 ${svgWidth} ${svgHeight}`}
      style={{ display: 'block', margin: '0 auto', overflow: 'visible' }}
    >
      <text
        x={svgWidth / 2}
        y={cy}
        textAnchor="middle"
        fontFamily={fontFamily}
        fontWeight={900}
        fontSize={fontSize}
        stroke={strokeColor}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
        strokeLinecap="round"
        paintOrder="stroke fill"
        fill={color}
      >
        {text}
      </text>
    </svg>
  );
};

export const HookBanner: React.FC<{ banner: BannerSpec; styleCfg: StyleConfig }> = ({ banner, styleCfg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const mode = banner.mode || styleCfg.banner_mode;
  if (!banner.enabled || mode === 'none' || !banner.line1) {
    return null;
  }

  const startF = Math.round((banner.start_s ?? 0.0) * fps);
  const endF = Math.round((banner.end_s ?? 2.8) * fps);
  const outStartF = Math.max(startF + 1, endF - Math.round(0.24 * fps));

  if (frame < startF || frame > endF) {
    return null;
  }

  const enterSp = spring({
    frame: Math.max(0, frame - startF),
    fps,
    config: { damping: 24, stiffness: 280, mass: 0.75 },
  });

  const exitT =
    frame >= outStartF
      ? interpolate(frame, [outStartF, endF], [0, 1], {
          easing: EDITORIAL_BEZIER,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;

  const opacity = Math.min(1, enterSp * 1.6) * (1 - exitT);
  const scale = interpolate(enterSp, [0, 1], [0.92, 1.0]) * interpolate(exitT, [0, 1], [1.0, 0.96]);
  const breathY = Math.sin((frame / fps) * 2.0) * 2.0;
  const translateY = interpolate(enterSp, [0, 1], [18, 0]) + interpolate(exitT, [0, 1], [0, -14]) + breathY;

  const padX = styleCfg.safe_zone.symmetric_x_padding_px;
  const innerW = styleCfg.safe_zone.right_rail_x_px ? 1080 - padX * 2 : 752;
  const accent = styleCfg.colors.accent;
  const primaryTxt = styleCfg.colors.speakers.guest || '#FFFFFF';
  const compactTopHeadline = mode === 'headline-box' && styleCfg.safe_zone.banner_y_px <= 200;
  const baseBannerPx = styleCfg.typography.banner_font_size_px || 38;

  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        width: '100%',
        paddingLeft: compactTopHeadline ? Math.max(padX, 260) : padX,
        paddingRight: padX,
        boxSizing: 'border-box',
        top: styleCfg.safe_zone.banner_y_px,
        display: 'flex',
        flexDirection: 'column',
        alignItems: compactTopHeadline ? 'flex-end' : 'center',
        textAlign: compactTopHeadline ? 'left' : 'center',
        opacity,
        transform: `translateY(${translateY.toFixed(2)}px) scale(${scale.toFixed(4)})`,
      }}
    >
      {mode === 'bicolor-2line' ? (
        <>
          <BannerStrokeLine
            text={banner.line1}
            color={primaryTxt}
            strokeColor={styleCfg.colors.stroke}
            fontFamily={styleCfg.typography.font_family}
            fontSize={styleCfg.typography.banner_font_size_px}
            strokeWidth={styleCfg.typography.stroke_width_px}
            svgWidth={innerW}
          />
          {banner.line2 ? (
            <div style={{ marginTop: 2 }}>
              <BannerStrokeLine
                text={banner.line2}
                color={accent}
                strokeColor={styleCfg.colors.stroke}
                fontFamily={styleCfg.typography.font_family}
                fontSize={styleCfg.typography.banner_font_size_px}
                strokeWidth={styleCfg.typography.stroke_width_px}
                svgWidth={innerW}
              />
            </div>
          ) : null}
        </>
      ) : null}

      {mode === 'pill-tag' ? (
        <div
          style={{
            backgroundColor: styleCfg.colors.surface,
            border: '1px solid rgba(255, 255, 255, 0.18)',
            boxShadow: '0 12px 28px rgba(0, 0, 0, 0.45)',
            borderRadius: 999,
            padding: '12px 26px',
            display: 'inline-flex',
            alignItems: 'center',
            gap: 12,
          }}
        >
          <span style={{ width: 10, height: 10, borderRadius: 99, backgroundColor: accent, display: 'inline-block' }} />
          <span
            style={{
              fontFamily: styleCfg.typography.card_font_family || styleCfg.typography.font_family,
              fontSize: 32,
              fontWeight: 800,
              color: '#FFFFFF',
            }}
          >
            {banner.line1}
            {banner.line2 ? ` ${banner.line2}` : ''}
          </span>
        </div>
      ) : null}

      {mode === 'headline-box' ? (
        <div
          style={{
            backgroundColor: hexToRgba(styleCfg.colors.background, 0.90),
            border: '1px solid rgba(255, 255, 255, 0.16)',
            borderLeft: `6px solid ${accent}`,
            boxShadow: '0 14px 30px rgba(0, 0, 0, 0.44)',
            borderRadius: 16,
            padding: compactTopHeadline ? '10px 20px' : '14px 24px',
            maxWidth: compactTopHeadline ? 640 : innerW,
            textAlign: 'left',
          }}
        >
          <div
            style={{
              fontFamily: styleCfg.typography.card_font_family || styleCfg.typography.font_family,
              fontSize: baseBannerPx,
              fontWeight: 800,
              color: '#FFFFFF',
              lineHeight: 1.15,
              letterSpacing: '-0.02em',
            }}
          >
            {banner.line1}
          </div>
          {banner.line2 ? (
            <div
              style={{
                fontFamily: styleCfg.typography.card_font_family || styleCfg.typography.font_family,
                fontSize: Math.max(24, baseBannerPx - 4),
                fontWeight: 800,
                color: accent,
                lineHeight: 1.18,
                marginTop: 4,
              }}
            >
              {banner.line2}
            </div>
          ) : null}
        </div>
      ) : null}
    </div>
  );
};
