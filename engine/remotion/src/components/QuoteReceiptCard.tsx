import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { CardSpec, StyleConfig } from '../types';

const EXPO_IN_EXIT = Easing.bezier(0.7, 0, 0.84, 0);

export const QuoteReceiptCard: React.FC<{ card: CardSpec; styleCfg: StyleConfig }> = ({ card, styleCfg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const startF = Math.round(card.start_s * fps);
  const endF = Math.round(card.end_s * fps);
  const exitStartF = Math.max(startF + 1, endF - Math.round(0.32 * fps));

  if (frame < startF || frame > endF) return null;

  const sp = spring({ frame: Math.max(0, frame - startF), fps, config: { damping: 24, stiffness: 250, mass: 0.8 } });
  const exitT =
    frame >= exitStartF
      ? interpolate(frame, [exitStartF, endF], [0, 1], { easing: EXPO_IN_EXIT, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })
      : 0;

  const sweepSp = spring({ frame: Math.max(0, frame - startF - 6), fps, config: { damping: 26, stiffness: 180, mass: 0.9 } });
  const opacity = Math.min(1, sp * 1.4) * (1 - exitT);
  const scale = interpolate(sp, [0, 1], [0.95, 1.0]) * interpolate(exitT, [0, 1], [1.0, 0.96]);
  const transY = interpolate(sp, [0, 1], [16, 0]) + interpolate(exitT, [0, 1], [0, -12]);

  return (
    <div
      style={{
        position: 'absolute',
        left: 72,
        width: 680,
        top: 235,
        padding: '18px 24px',
        borderRadius: 14,
        backgroundColor: 'rgba(15, 18, 24, 0.94)',
        border: '1px solid rgba(255, 255, 255, 0.16)',
        borderLeft: `5px solid ${styleCfg.colors.accent}`,
        boxShadow: '0 12px 30px rgba(0, 0, 0, 0.45)',
        opacity,
        transform: `translateY(${transY.toFixed(2)}px) scale(${scale.toFixed(4)})`,
      }}
    >
      {card.source ? (
        <div
          style={{
            fontFamily: styleCfg.typography.mono_font_family || 'Consolas, monospace',
            fontSize: 18,
            fontWeight: 700,
            color: styleCfg.colors.text_muted || '#CBD5E1',
            marginBottom: 8,
          }}
        >
          {card.source}
        </div>
      ) : null}
      <div
        style={{
          fontFamily: styleCfg.typography.card_font_family || 'Arial, sans-serif',
          fontSize: 28,
          fontWeight: 700,
          lineHeight: 1.3,
          color: '#FFFFFF',
        }}
      >
        {card.quote || card.title}
      </div>
      {card.highlight ? (
        <div
          style={{
            marginTop: 10,
            position: 'relative',
            display: 'inline-block',
            padding: '4px 10px',
            borderRadius: 6,
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 0,
              bottom: 0,
              width: `${Math.round(sweepSp * 100)}%`,
              backgroundColor: styleCfg.colors.accent,
              opacity: 0.25,
            }}
          />
          <span
            style={{
              position: 'relative',
              fontFamily: styleCfg.typography.card_font_family || 'Arial, sans-serif',
              fontSize: 22,
              fontWeight: 800,
              color: styleCfg.colors.accent,
            }}
          >
            {card.highlight}
          </span>
        </div>
      ) : null}
    </div>
  );
};
