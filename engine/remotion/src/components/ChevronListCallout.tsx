import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ChevronListSpec, StyleConfig } from '../types';

const EXPO_IN_EXIT = Easing.bezier(0.7, 0, 0.84, 0);

export const ChevronListCallout: React.FC<{
  lists?: ChevronListSpec[];
  styleCfg: StyleConfig;
}> = ({ lists = [], styleCfg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!lists.length) return null;

  return (
    <>
      {lists.map((listSpec, idx) => {
        const startF = Math.round(listSpec.start_s * fps);
        const endF = Math.round(listSpec.end_s * fps);
        if (frame < startF || frame > endF) return null;

        const exitStartF = Math.max(startF + 1, endF - Math.round(0.3 * fps));
        const sp = spring({
          frame: Math.max(0, frame - startF),
          fps,
          config: { damping: 24, stiffness: 250, mass: 0.82 },
        });
        const exitT =
          frame >= exitStartF
            ? interpolate(frame, [exitStartF, endF], [0, 1], {
                easing: EXPO_IN_EXIT,
                extrapolateLeft: 'clamp',
                extrapolateRight: 'clamp',
              })
            : 0;

        const posMode = listSpec.position ?? 'lower-safe';
        const isLight = posMode === 'top-wall' && listSpec.theme === 'light';
        const bg = isLight ? styleCfg.colors.surface_light || '#F4F4F5' : 'rgba(11, 13, 16, 0.86)';
        const border = isLight ? '1px solid rgba(24, 24, 27, 0.14)' : '1px solid rgba(255, 255, 255, 0.18)';
        const inkMain = isLight ? styleCfg.colors.ink_dark || '#18181B' : '#FFFFFF';
        const inkMuted = isLight ? styleCfg.colors.ink_muted || '#52525B' : styleCfg.colors.text_muted || '#CBD5E1';
        const accent = styleCfg.colors.accent;
        const fontFam = styleCfg.typography.card_font_family || styleCfg.typography.font_family;

        const breathY = Math.sin((frame / fps) * 2.0) * 1.2;
        const opacity = Math.min(1, sp * 1.45) * (1 - exitT);
        const scale = interpolate(sp, [0, 1], [0.96, 1.0]) * interpolate(exitT, [0, 1], [1.0, 0.96]);
        const transY = interpolate(sp, [0, 1], [16, 0]) + interpolate(exitT, [0, 1], [0, -12]) + breathY;

        return (
          <div
            key={`chev-${idx}`}
            style={{
              position: 'absolute',
              left: 72,
              ...(posMode === 'top-wall' ? { top: 288 } : { bottom: 745 }),
              maxWidth: 620,
              padding: '14px 20px',
              borderRadius: 14,
              backgroundColor: bg,
              border,
              borderLeft: `5px solid ${accent}`,
              boxShadow: '0 10px 26px rgba(0, 0, 0, 0.42)',
              opacity,
              transform: `translateY(${transY.toFixed(2)}px) scale(${scale.toFixed(4)})`,
              boxSizing: 'border-box',
            }}
          >
            {listSpec.eyebrow ? (
              <div
                style={{
                  fontFamily: styleCfg.typography.mono_font_family || fontFam,
                  fontSize: 18,
                  fontWeight: 700,
                  color: inkMuted,
                  marginBottom: 4,
                  letterSpacing: '0.04em',
                }}
              >
                {listSpec.eyebrow}
              </div>
            ) : null}
            {listSpec.title ? (
              <div
                style={{
                  fontFamily: fontFam,
                  fontSize: 28,
                  fontWeight: 800,
                  color: inkMain,
                  marginBottom: 10,
                  lineHeight: 1.2,
                }}
              >
                {listSpec.title}
              </div>
            ) : null}

            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {listSpec.items.map((it, iIdx) => {
                const itF = Math.round(it.trigger_s * fps);
                if (frame < itF) return null;
                const itSp = spring({
                  frame: Math.max(0, frame - itF),
                  fps,
                  config: { damping: 22, stiffness: 280, mass: 0.78 },
                });
                return (
                  <div
                    key={`ch-item-${iIdx}`}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 10,
                      opacity: Math.min(1, itSp * 1.45),
                      transform: `translateX(${interpolate(itSp, [0, 1], [16, 0]).toFixed(2)}px)`,
                    }}
                  >
                    <span
                      style={{
                        fontFamily: fontFam,
                        fontSize: 26,
                        fontWeight: 900,
                        color: accent,
                        lineHeight: 1,
                      }}
                    >
                      &gt;
                    </span>
                    <span
                      style={{
                        fontFamily: fontFam,
                        fontSize: 25,
                        fontWeight: 700,
                        color: inkMain,
                        lineHeight: 1.25,
                      }}
                    >
                      {it.label}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        );
      })}
    </>
  );
};
