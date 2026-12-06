import React from 'react';
import {
  Easing,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { InterstitialSpec, StyleConfig } from '../types';

const EXPO_IN_EXIT = Easing.bezier(0.7, 0, 0.84, 0);
const SMOOTH_OUT = Easing.bezier(0.22, 1, 0.36, 1);

const normalizeTok = (s: string): string =>
  s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^A-Z0-9']/gi, '').toUpperCase();

const isHexDark = (hex: string): boolean => {
  const clean = hex.replace('#', '').trim();
  if (clean.length !== 6) return true;
  const r = parseInt(clean.slice(0, 2), 16);
  const g = parseInt(clean.slice(2, 4), 16);
  const b = parseInt(clean.slice(4, 6), 16);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b < 140;
};

const SubtleMotif: React.FC<{ icon?: string; color: string }> = ({ icon, color }) => {
  if (!icon || icon === 'none') return null;

  let glyph: React.ReactNode = null;
  if (icon === 'trojan') {
    glyph = (
      <path
        d="M17 45h30v6H17v-6Zm4-4 3-13-6-3 5-10 6 2 5-6 4 5c7 2 11 9 11 17v8H21Zm10-21a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5Z"
        fill={color}
      />
    );
  } else if (icon === 'shield') {
    glyph = (
      <path
        d="M32 10 14 18v14c0 11 7.6 20.6 18 24 10.4-3.4 18-13 18-24V18L32 10Z"
        fill={color}
      />
    );
  } else if (icon === 'alert') {
    glyph = <path d="M32 11 10 50h44L32 11Zm-3 15h6v12h-6V26Zm0 16h6v5h-6v-5Z" fill={color} />;
  } else if (icon === 'bolt') {
    glyph = <path d="M35 10 15 35h14l-3 19 22-27H34l1-17Z" fill={color} />;
  } else if (icon === 'chart') {
    glyph = (
      <path
        d="M14 48h36v5H14v-5Zm3-14h7v11h-7V34Zm11-10h7v21h-7V24Zm11-10h7v31h-7V14Z"
        fill={color}
      />
    );
  }
  if (!glyph) return null;

  return (
    <svg width={340} height={340} viewBox="0 0 64 64" style={{ display: 'block' }}>
      {glyph}
    </svg>
  );
};

export const InterstitialScene: React.FC<{
  interstitials?: InterstitialSpec[];
  styleCfg: StyleConfig;
}> = ({ interstitials = [], styleCfg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!interstitials.length) return null;

  const sec = frame / fps;

  return (
    <>
      {interstitials.map((item, idx) => {
        const startF = Math.round(item.start_s * fps);
        const endF = Math.round(item.end_s * fps);
        if (frame < startF || frame > endF) return null;

        const relF = Math.max(0, frame - startF);
        const totalRelF = Math.max(1, endF - startF);
        const exitStartF = Math.max(startF + 1, endF - Math.round(0.2 * fps));
        const enterSp = spring({
          frame: relF,
          fps,
          config: { damping: 24, stiffness: 290, mass: 0.78 },
        });
        const exitT =
          frame >= exitStartF
            ? interpolate(frame, [exitStartF, endF], [0, 1], {
                easing: EXPO_IN_EXIT,
                extrapolateLeft: 'clamp',
                extrapolateRight: 'clamp',
              })
            : 0;

        const opacity = Math.min(1, enterSp * 1.6) * (1 - exitT);
        const fontFam = styleCfg.typography.card_font_family || styleCfg.typography.font_family;
        const accent = styleCfg.colors.accent;
        const accentSec = styleCfg.colors.accent_secondary || accent;

        if (item.type === 'color-block') {
          const bgColor = item.bg_color || styleCfg.colors.interstitial_bg || styleCfg.colors.background;
          const darkBg = isHexDark(bgColor);
          const inkHero = darkBg ? '#FFFFFF' : styleCfg.colors.ink_dark || '#07202B';
          const pillBg = styleCfg.colors.pill_bg || accent;
          const pillInk = styleCfg.colors.pill_text || (isHexDark(pillBg) ? '#FFFFFF' : styleCfg.colors.background);
          const empClean = item.accent_word ? normalizeTok(item.accent_word) : '';
          const lines = item.lines && item.lines.length ? item.lines : item.headline ? [item.headline] : [];

          const driftScale = interpolate(relF, [0, totalRelF], [1.0, 1.04], {
            easing: SMOOTH_OUT,
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          });
          const driftX = Math.sin((frame / fps) * 2.1) * 5.0;
          const driftY = Math.cos((frame / fps) * 1.7) * 4.0;
          const patId = `cb-dots-${idx}`;
          const barPct = interpolate(relF, [0, totalRelF], [12, 100], {
            easing: SMOOTH_OUT,
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          });
          const wordTimings = item.word_timings || [];
          let runningWordIdx = 0;

          return (
            <div
              key={`int-cb-${idx}`}
              style={{
                position: 'absolute',
                inset: 0,
                backgroundColor: bgColor,
                opacity,
                overflow: 'hidden',
              }}
            >
              {/* Radial depth gradient */}
              <div
                style={{
                  position: 'absolute',
                  inset: -40,
                  background: darkBg
                    ? 'radial-gradient(circle at 46% 36%, rgba(255, 255, 255, 0.11) 0%, rgba(0, 0, 0, 0.34) 100%)'
                    : 'radial-gradient(circle at 46% 36%, rgba(255, 255, 255, 0.35) 0%, rgba(0, 0, 0, 0.14) 100%)',
                  transform: `scale(${driftScale.toFixed(4)}) translate(${driftX.toFixed(2)}px, ${driftY.toFixed(2)}px)`,
                }}
              />

              {/* Subtle geometric dot grid */}
              <svg
                width={1080}
                height={1920}
                viewBox="0 0 1080 1920"
                style={{
                  position: 'absolute',
                  inset: 0,
                  opacity: 0.06,
                  transform: `scale(${driftScale.toFixed(4)}) translate(${(-driftX * 1.2).toFixed(2)}px, ${(driftY * 1.2).toFixed(2)}px)`,
                }}
              >
                <defs>
                  <pattern id={patId} width={44} height={44} patternUnits="userSpaceOnUse">
                    <circle cx={22} cy={22} r={2} fill={inkHero} />
                  </pattern>
                </defs>
                <rect width={1080} height={1920} fill={`url(#${patId})`} />
              </svg>

              {/* Optional faint architectural motif watermarked cleanly without cramped corner box */}
              {item.icon && item.icon !== 'none' ? (
                <div
                  style={{
                    position: 'absolute',
                    right: 120,
                    bottom: 430,
                    opacity: 0.09,
                    transform: `scale(${driftScale.toFixed(4)}) translateY(${(-driftY * 1.5).toFixed(2)}px)`,
                  }}
                >
                  <SubtleMotif icon={item.icon} color={accent} />
                </div>
              ) : null}

              {/* Safe-zone centered full-width hero typography */}
              <div
                style={{
                  position: 'absolute',
                  top: 360,
                  bottom: 480,
                  left: 96,
                  right: 164,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                  alignItems: 'center',
                  textAlign: 'center',
                }}
              >
                {item.eyebrow ? (
                  <div
                    style={{
                      marginBottom: 28,
                      padding: '8px 20px',
                      borderRadius: 999,
                      backgroundColor: darkBg ? 'rgba(255, 255, 255, 0.10)' : 'rgba(7, 32, 43, 0.10)',
                      border: `1px solid ${darkBg ? 'rgba(255, 255, 255, 0.22)' : 'rgba(7, 32, 43, 0.20)'}`,
                      fontFamily: styleCfg.typography.mono_font_family || fontFam,
                      fontSize: 22,
                      fontWeight: 800,
                      color: darkBg ? accent : inkHero,
                      letterSpacing: '0.08em',
                      transform: `translateY(${interpolate(enterSp, [0, 1], [14, 0]).toFixed(2)}px)`,
                    }}
                  >
                    {item.eyebrow}
                  </div>
                ) : null}

                <div style={{ display: 'flex', flexDirection: 'column', gap: 12, width: '100%', alignItems: 'center' }}>
                  {lines.map((ln, lIdx) => {
                    const lineTrigS = item.line_triggers_s?.[lIdx];
                    const lineRelF =
                      lineTrigS !== undefined ? Math.max(0, frame - Math.round(lineTrigS * fps)) : Math.max(0, relF - lIdx * 6);
                    const lineVisible = lineTrigS === undefined || frame >= Math.round(lineTrigS * fps);
                    const lSp = spring({
                      frame: lineRelF,
                      fps,
                      config: { damping: 24, stiffness: 280, mass: 0.78 },
                    });
                    const lY = interpolate(lSp, [0, 1], [26, 0]);
                    const toks = ln.split(' ').filter(Boolean);

                    return (
                      <div
                        key={`cb-ln-${lIdx}`}
                        style={{
                          width: '100%',
                          display: 'flex',
                          flexWrap: 'wrap',
                          justifyContent: 'center',
                          alignItems: 'center',
                          gap: '6px 14px',
                          fontFamily: fontFam,
                          fontSize: 82,
                          fontWeight: 900,
                          lineHeight: 1.05,
                          letterSpacing: '-0.03em',
                          color: inkHero,
                          opacity: lineVisible ? Math.min(1, lSp * 1.45) : 0,
                          transform: `translateY(${lY.toFixed(2)}px)`,
                        }}
                      >
                        {toks.map((tok, tIdx) => {
                          const wIdx = runningWordIdx++;
                          const wt = wordTimings[wIdx];
                          const tokSpoken = wt ? sec >= wt.start_s : lineVisible;
                          const isEmph = Boolean(empClean && normalizeTok(tok) === empClean);
                          const tokOpacity = wt ? (tokSpoken ? 1 : 0.25) : 1;

                          if (isEmph) {
                            return (
                              <span
                                key={`tok-${tIdx}`}
                                style={{
                                  display: 'inline-block',
                                  backgroundColor: tokSpoken ? pillBg : 'rgba(255, 255, 255, 0.12)',
                                  color: tokSpoken ? pillInk : inkHero,
                                  borderRadius: 14,
                                  padding: '4px 18px',
                                  lineHeight: 1.05,
                                  opacity: tokOpacity,
                                }}
                              >
                                {tok}
                              </span>
                            );
                          }
                          return (
                            <span key={`tok-${tIdx}`} style={{ opacity: tokOpacity }}>
                              {tok}
                            </span>
                          );
                        })}
                      </div>
                    );
                  })}
                </div>

                {item.subline ? (
                  <div
                    style={{
                      marginTop: 28,
                      fontFamily: fontFam,
                      fontSize: 32,
                      fontWeight: 600,
                      lineHeight: 1.25,
                      color: darkBg ? 'rgba(255, 255, 255, 0.86)' : 'rgba(7, 32, 43, 0.78)',
                      opacity: Math.min(1, enterSp * 1.4),
                    }}
                  >
                    {item.subline}
                  </div>
                ) : null}

                <div
                  style={{
                    marginTop: 32,
                    width: 300,
                    height: 5,
                    borderRadius: 999,
                    backgroundColor: darkBg ? 'rgba(255, 255, 255, 0.18)' : 'rgba(7, 32, 43, 0.16)',
                    overflow: 'hidden',
                  }}
                >
                  <div
                    style={{
                      width: `${barPct.toFixed(2)}%`,
                      height: '100%',
                      borderRadius: 999,
                      backgroundColor: pillBg,
                    }}
                  />
                </div>
              </div>
            </div>
          );
        }

        // Mode B: Editorial Split Card (82% top framed speaker video + bold balanced lower typography)
        const bgSurface = item.bg_color || styleCfg.colors.surface_light || '#F4F6F8';
        const darkSurface = isHexDark(bgSurface);
        const inkMain = darkSurface ? '#FFFFFF' : styleCfg.colors.ink_dark || '#07202B';
        const accentColor = darkSurface ? accent : styleCfg.colors.accent_secondary || styleCfg.colors.ink_dark || '#07202B';
        const eyebrowBg = darkSurface ? 'rgba(255, 255, 255, 0.12)' : styleCfg.colors.ink_dark || '#07202B';
        const eyebrowInk = darkSurface ? accent : styleCfg.colors.brand_lime || '#D9F95F';
        const gridColor = darkSurface ? '#FFFFFF' : styleCfg.colors.ink_dark || '#07202B';
        const gridPatId = `ed-grid-${idx}`;

        const pipW = 886; // 82% of 1080
        const pipH = 590;
        const pipLeft = Math.round((1080 - pipW) / 2);
        const boxTop = 268;

        const videoZoom = interpolate(relF, [0, totalRelF], [1.0, 1.04], {
          easing: SMOOTH_OUT,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });
        const cardScale = interpolate(enterSp, [0, 1], [0.96, 1.0]);
        const gridDrift = Math.sin((frame / fps) * 1.9) * 3.5;
        const listItems = (item.items || []).slice(0, 2);
        const hasPipVideo = Boolean(item.pip_video_public_path);

        return (
          <div
            key={`int-split-${idx}`}
            style={{
              position: 'absolute',
              inset: 0,
              backgroundColor: bgSurface,
              opacity,
              overflow: 'hidden',
            }}
          >
            {/* Subtle architectural micro-grid */}
            <svg
              width={1080}
              height={1920}
              viewBox="0 0 1080 1920"
              style={{
                position: 'absolute',
                inset: 0,
                opacity: 0.055,
                transform: `translate(${gridDrift.toFixed(2)}px, ${(-gridDrift).toFixed(2)}px)`,
              }}
            >
              <defs>
                <pattern id={gridPatId} width={48} height={48} patternUnits="userSpaceOnUse">
                  <path d="M 48 0 L 0 0 0 48" fill="none" stroke={gridColor} strokeWidth={1.2} />
                </pattern>
              </defs>
              <rect width={1080} height={1920} fill={`url(#${gridPatId})`} />
            </svg>

            {/* Upper Half: Wide rounded 82% editorial speaker video box */}
            {hasPipVideo && item.pip_video_public_path ? (
              <div
                style={{
                  position: 'absolute',
                  left: pipLeft,
                  top: boxTop,
                  width: pipW,
                  height: pipH,
                  borderRadius: 28,
                  overflow: 'hidden',
                  border: `1px solid ${darkSurface ? 'rgba(255, 255, 255, 0.16)' : 'rgba(7, 32, 43, 0.14)'}`,
                  boxShadow: '0 18px 42px rgba(0, 0, 0, 0.16)',
                  backgroundColor: styleCfg.colors.background,
                  transform: `scale(${cardScale.toFixed(4)})`,
                }}
              >
                <Sequence from={startF} durationInFrames={totalRelF} layout="none">
                  <OffthreadVideo
                    src={staticFile(item.pip_video_public_path)}
                    muted
                    style={{
                      width: '100%',
                      height: '100%',
                      objectFit: 'cover',
                      objectPosition: item.pip_object_position || '50% 38%',
                      transform: `scale(${((item.pip_scale ?? 1.0) * videoZoom).toFixed(4)})`,
                    }}
                  />
                </Sequence>
              </div>
            ) : (
              <div
                style={{
                  position: 'absolute',
                  left: pipLeft,
                  top: boxTop,
                  width: pipW,
                  height: pipH,
                  borderRadius: 28,
                  border: `2px solid ${accentColor}`,
                }}
              />
            )}

            {/* Lower Half: Large high-contrast editorial typography & max 2 bullets */}
            <div
              style={{
                position: 'absolute',
                left: 97,
                right: 168,
                top: boxTop + pipH + 36,
                display: 'flex',
                flexDirection: 'column',
                gap: 16,
                transform: `translateY(${interpolate(enterSp, [0, 1], [18, 0]).toFixed(2)}px)`,
              }}
            >
              {item.eyebrow ? (
                <div
                  style={{
                    alignSelf: 'flex-start',
                    padding: '7px 16px',
                    borderRadius: 10,
                    backgroundColor: eyebrowBg,
                    fontFamily: styleCfg.typography.mono_font_family || fontFam,
                    fontSize: 21,
                    fontWeight: 800,
                    color: eyebrowInk,
                    letterSpacing: '0.06em',
                  }}
                >
                  {item.eyebrow}
                </div>
              ) : null}

              {item.headline ? (
                <div
                  style={{
                    fontFamily: fontFam,
                    fontSize: 58,
                    fontWeight: 900,
                    lineHeight: 1.08,
                    letterSpacing: '-0.025em',
                    color: inkMain,
                    borderLeft: `6px solid ${accentColor}`,
                    paddingLeft: 20,
                  }}
                >
                  {item.headline}
                </div>
              ) : null}

              {listItems.length > 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginTop: 6 }}>
                  {listItems.map((sub, sIdx) => {
                    const trg = sub.trigger_s !== undefined ? Math.round(sub.trigger_s * fps) : startF + sIdx * 10;
                    if (frame < trg) return null;
                    const sSp = spring({
                      frame: Math.max(0, frame - trg),
                      fps,
                      config: { damping: 24, stiffness: 270, mass: 0.8 },
                    });
                    return (
                      <div
                        key={`pip-it-${sIdx}`}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: 14,
                          opacity: Math.min(1, sSp * 1.5),
                          transform: `translateX(${interpolate(sSp, [0, 1], [18, 0]).toFixed(2)}px)`,
                        }}
                      >
                        <span
                          style={{
                            fontFamily: fontFam,
                            fontSize: 36,
                            fontWeight: 900,
                            color: accentColor,
                            lineHeight: 1,
                          }}
                        >
                          &gt;
                        </span>
                        <span
                          style={{
                            fontFamily: fontFam,
                            fontSize: 35,
                            fontWeight: 700,
                            color: inkMain,
                            lineHeight: 1.18,
                          }}
                        >
                          {sub.label}
                        </span>
                      </div>
                    );
                  })}
                </div>
              ) : null}
            </div>
          </div>
        );
      })}
    </>
  );
};
