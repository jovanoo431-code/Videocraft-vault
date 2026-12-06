import React from 'react';
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { BrandSpec, InterstitialSpec, StyleConfig } from '../types';

const hexToRgba = (hex: string, alpha: number): string => {
  const clean = hex.replace('#', '').trim();
  if (clean.length !== 6) return `rgba(7, 32, 43, ${alpha})`;
  const r = parseInt(clean.slice(0, 2), 16);
  const g = parseInt(clean.slice(2, 4), 16);
  const b = parseInt(clean.slice(4, 6), 16);
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
};

const isHexLight = (hex?: string): boolean => {
  if (!hex) return true;
  const clean = hex.replace('#', '').trim();
  if (clean.length !== 6) return true;
  const r = parseInt(clean.slice(0, 2), 16);
  const g = parseInt(clean.slice(2, 4), 16);
  const b = parseInt(clean.slice(4, 6), 16);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b >= 140;
};

export const BrandOutroAndWatermark: React.FC<{
  brand?: BrandSpec;
  styleCfg: StyleConfig;
  interstitials?: InterstitialSpec[];
}> = ({ brand, styleCfg, interstitials = [] }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!brand || !brand.enabled || brand.mode === 'none') return null;

  const sec = frame / fps;
  const outroStartF = Math.round((brand.outro_start_s ?? sec + 10) * fps);
  const inOutro = Boolean(brand.has_outro && brand.outro_public_path && frame >= outroStartF);

  const activeInterstitial = interstitials.find((it) => sec >= it.start_s && sec < it.end_s);
  const needsContrastPill = Boolean(
    activeInterstitial?.type === 'editorial-pip' &&
      isHexLight(activeInterstitial.bg_color || styleCfg.colors.surface_light),
  );

  // 1. Outro full-screen animated brand screen
  if (inOutro && brand.outro_public_path) {
    const relOutroF = Math.max(0, frame - outroStartF);
    const enterSp = spring({
      frame: relOutroF,
      fps,
      config: { damping: 24, stiffness: 250, mass: 0.85 },
    });
    const pulseScale = 1 + 0.008 * Math.sin((relOutroF / fps) * 3.0);
    const scale = interpolate(enterSp, [0, 1], [0.94, 1.0]) * pulseScale;
    const opacity = Math.min(1, enterSp * 1.45);

    return (
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundColor: brand.outro_bg_color || styleCfg.colors.brand_navy || styleCfg.colors.background,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <Img
          src={staticFile(brand.outro_public_path)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            opacity,
            transform: `scale(${scale.toFixed(4)})`,
          }}
        />
      </div>
    );
  }

  // 2. Clean transparent watermark (discreet dark pill ONLY on light editorial-pip frames)
  if (brand.has_watermark && brand.logo_public_path && !inOutro) {
    const wmSp = spring({
      frame,
      fps,
      config: { damping: 26, stiffness: 220, mass: 0.85 },
    });
    const breath = 1 + 0.006 * Math.sin((frame / fps) * 1.6);
    const wmOp = Math.min(brand.watermark_opacity ?? 0.9, wmSp * 1.3);
    const topPx = brand.safe_top_y_px ?? 185;
    const maxW = brand.watermark_max_width_px ?? 175;
    const pos = brand.watermark_position || 'top-left';

    const posStyle: React.CSSProperties =
      pos === 'top-right'
        ? { top: topPx, right: 170 }
        : pos === 'bottom-left'
          ? { bottom: 470, left: 64 }
          : { top: topPx, left: 64 };

    return (
      <div
        style={{
          position: 'absolute',
          ...posStyle,
          opacity: wmOp,
          padding: needsContrastPill ? '8px 14px' : 0,
          borderRadius: 12,
          backgroundColor: needsContrastPill ? hexToRgba(styleCfg.colors.background, 0.88) : 'transparent',
          boxShadow: needsContrastPill ? '0 4px 14px rgba(0, 0, 0, 0.22)' : 'none',
          transform: `scale(${breath.toFixed(4)})`,
          display: 'flex',
          alignItems: 'center',
        }}
      >
        <Img
          src={staticFile(brand.logo_public_path)}
          style={{
            width: maxW,
            height: 'auto',
            objectFit: 'contain',
            display: 'block',
            filter: needsContrastPill ? 'none' : 'drop-shadow(0 3px 10px rgba(0, 0, 0, 0.55))',
          }}
        />
      </div>
    );
  }

  return null;
};
