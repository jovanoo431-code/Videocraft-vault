import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { LowerThirdSpec, StyleConfig } from '../types';

const EXPO_IN_EXIT = Easing.bezier(0.7, 0, 0.84, 0);

export const SpeakerLowerThird: React.FC<{
  lowerThirds?: LowerThirdSpec[];
  styleCfg: StyleConfig;
}> = ({ lowerThirds = [], styleCfg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!lowerThirds.length) return null;

  return (
    <>
      {lowerThirds.map((lt, idx) => {
        const startF = Math.round(lt.start_s * fps);
        const endF = Math.round(lt.end_s * fps);
        if (frame < startF || frame > endF) return null;

        const exitStartF = Math.max(startF + 1, endF - Math.round(0.28 * fps));
        const enterSp = spring({
          frame: Math.max(0, frame - startF),
          fps,
          config: { damping: 24, stiffness: 280, mass: 0.8 },
        });
        const barSp = spring({
          frame: Math.max(0, frame - startF - 2),
          fps,
          config: { damping: 22, stiffness: 260, mass: 0.75 },
        });
        const exitT =
          frame >= exitStartF
            ? interpolate(frame, [exitStartF, endF], [0, 1], {
                easing: EXPO_IN_EXIT,
                extrapolateLeft: 'clamp',
                extrapolateRight: 'clamp',
              })
            : 0;

        const opacity = Math.min(1, enterSp * 1.45) * (1 - exitT);
        const slideX = interpolate(enterSp, [0, 1], [-26, 0]) + interpolate(exitT, [0, 1], [0, -18]);
        const topPos = lt.position === 'lower-left' ? 1365 : 1045;
        const accent = styleCfg.colors.accent;
        const fontFam = styleCfg.typography.card_font_family || styleCfg.typography.font_family;

        return (
          <div
            key={`lt-${idx}-${lt.name}`}
            style={{
              position: 'absolute',
              left: 72,
              top: topPos,
              maxWidth: 660,
              display: 'flex',
              alignItems: 'center',
              gap: 14,
              padding: '12px 22px 12px 16px',
              borderRadius: 12,
              backgroundColor: 'rgba(11, 13, 16, 0.84)',
              border: '1px solid rgba(255, 255, 255, 0.16)',
              boxShadow: '0 8px 24px rgba(0, 0, 0, 0.36)',
              opacity,
              transform: `translateX(${slideX.toFixed(2)}px)`,
            }}
          >
            <div
              style={{
                width: 6,
                height: lt.role ? 54 : 34,
                borderRadius: 4,
                backgroundColor: accent,
                transform: `scaleY(${Math.min(1, barSp).toFixed(4)})`,
                transformOrigin: 'top center',
              }}
            />
            <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              <div
                style={{
                  fontFamily: fontFam,
                  fontSize: 30,
                  fontWeight: 800,
                  lineHeight: 1.15,
                  color: '#FFFFFF',
                  letterSpacing: '-0.01em',
                }}
              >
                {lt.name}
              </div>
              {lt.role ? (
                <div
                  style={{
                    fontFamily: fontFam,
                    fontSize: 21,
                    fontWeight: 500,
                    lineHeight: 1.2,
                    color: styleCfg.colors.text_muted || '#CBD5E1',
                  }}
                >
                  {lt.role}
                </div>
              ) : null}
            </div>
          </div>
        );
      })}
    </>
  );
};
