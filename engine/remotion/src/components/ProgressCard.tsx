import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { CardSpec, StyleConfig } from '../types';

const EXPO_IN_EXIT = Easing.bezier(0.7, 0, 0.84, 0);

export const ProgressCard: React.FC<{ card: CardSpec; styleCfg: StyleConfig }> = ({ card, styleCfg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const startF = Math.round(card.start_s * fps);
  const endF = Math.round(card.end_s * fps);
  const exitStartF = Math.max(startF + 1, endF - Math.round(0.34 * fps));

  if (frame < startF || frame > endF) return null;

  const cardSpring = spring({
    frame: Math.max(0, frame - startF),
    fps,
    config: { damping: 24, stiffness: 240, mass: 0.85 },
  });
  const cardExit =
    frame >= exitStartF
      ? interpolate(frame, [exitStartF, endF], [0, 1], {
          easing: EXPO_IN_EXIT,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;

  const breathY = Math.sin((frame / fps) * 2.0) * 1.2;
  const opacity = Math.min(1, cardSpring * 1.4) * (1 - cardExit);
  const scale = interpolate(cardSpring, [0, 1], [0.96, 1.0]) * interpolate(cardExit, [0, 1], [1.0, 0.96]);
  const transY = interpolate(cardSpring, [0, 1], [16, 0]) + interpolate(cardExit, [0, 1], [0, -12]) + breathY;

  const items = card.items || [];

  const useLowerSafe =
    (card.position ?? (styleCfg.card_style === 'top-wall-dark' ? 'top-wall' : 'lower-safe')) === 'lower-safe';

  return (
    <div
      style={{
        position: 'absolute',
        left: 72,
        width: 580,
        ...(useLowerSafe ? { bottom: 745 } : { top: 235 }),
        padding: '16px 22px',
        borderRadius: 14,
        backgroundColor: 'rgba(15, 18, 24, 0.92)',
        border: '1px solid rgba(255, 255, 255, 0.16)',
        boxShadow: '0 10px 26px rgba(0, 0, 0, 0.45)',
        opacity,
        transform: `translateY(${transY.toFixed(2)}px) scale(${scale.toFixed(4)})`,
      }}
    >
      {card.eyebrow ? (
        <div
          style={{
            fontFamily: styleCfg.typography.card_font_family || 'Arial, sans-serif',
            fontSize: 20,
            fontWeight: 700,
            color: styleCfg.colors.text_muted || '#CBD5E1',
            marginBottom: 8,
            letterSpacing: '0.04em',
          }}
        >
          {card.eyebrow}
        </div>
      ) : null}

      {items.map((item) => {
        const pStart = Math.round(item.trigger_s * fps);
        if (frame < pStart) return null;
        const pSpring = spring({
          frame: frame - pStart,
          fps,
          config: { damping: 22, stiffness: 260, mass: 0.8 },
        });
        return (
          <div
            key={item.num}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              marginTop: 8,
              opacity: Math.min(1, pSpring * 1.5),
              transform: `translateY(${interpolate(pSpring, [0, 1], [10, 0]).toFixed(1)}px)`,
            }}
          >
            <span
              style={{
                fontFamily: styleCfg.typography.mono_font_family || 'Consolas, monospace',
                fontSize: 22,
                fontWeight: 700,
                fontVariantNumeric: 'tabular-nums',
                color: styleCfg.colors.accent,
              }}
            >
              {item.num}
            </span>
            <span
              style={{
                fontFamily: styleCfg.typography.card_font_family || 'Arial, sans-serif',
                fontSize: 27,
                fontWeight: 700,
                color: '#FFFFFF',
              }}
            >
              {item.label}
            </span>
          </div>
        );
      })}
    </div>
  );
};
