import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { CardSpec, StyleConfig } from '../types';

const EXPO_IN_EXIT = Easing.bezier(0.7, 0, 0.84, 0);

export const StatCallout: React.FC<{ card: CardSpec; styleCfg: StyleConfig }> = ({ card, styleCfg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const startF = Math.round(card.start_s * fps);
  const endF = Math.round(card.end_s * fps);
  const exitStartF = Math.max(startF + 1, endF - Math.round(0.3 * fps));

  if (frame < startF || frame > endF) return null;

  const sp = spring({ frame: Math.max(0, frame - startF), fps, config: { damping: 22, stiffness: 280, mass: 0.8 } });
  const exitT =
    frame >= exitStartF
      ? interpolate(frame, [exitStartF, endF], [0, 1], { easing: EXPO_IN_EXIT, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })
      : 0;

  const opacity = Math.min(1, sp * 1.4) * (1 - exitT);
  const scale = interpolate(sp, [0, 1], [0.9, 1.0]) * interpolate(exitT, [0, 1], [1.0, 0.94]);
  const transY = interpolate(sp, [0, 1], [20, 0]) + interpolate(exitT, [0, 1], [0, -14]);

  return (
    <div
      style={{
        position: 'absolute',
        left: 72,
        top: 235,
        padding: '16px 26px',
        borderRadius: 14,
        backgroundColor: 'rgba(15, 18, 24, 0.92)',
        border: '1px solid rgba(255, 255, 255, 0.16)',
        boxShadow: '0 12px 28px rgba(0, 0, 0, 0.45)',
        opacity,
        transform: `translateY(${transY.toFixed(2)}px) scale(${scale.toFixed(4)})`,
      }}
    >
      <div
        style={{
          fontFamily: styleCfg.typography.font_family,
          fontSize: 64,
          fontWeight: 900,
          lineHeight: 1.05,
          fontVariantNumeric: 'tabular-nums',
          color: styleCfg.colors.accent,
        }}
      >
        {card.value}
      </div>
      {card.label ? (
        <div
          style={{
            fontFamily: styleCfg.typography.card_font_family || 'Arial, sans-serif',
            fontSize: 24,
            fontWeight: 700,
            color: '#FFFFFF',
            marginTop: 6,
          }}
        >
          {card.label}
        </div>
      ) : null}
    </div>
  );
};
