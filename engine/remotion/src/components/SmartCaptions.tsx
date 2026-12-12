import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { BrandSpec, CaptionCue, ComicCardSpec, InterstitialSpec, StyleConfig } from '../types';

const normalizeToken = (s: string): string =>
  s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^A-Z0-9']/gi, '').toUpperCase();

const StrokeLine: React.FC<{
  tokens: Array<{ text: string; fill: string; fontSize: number }>;
  fontFamily: string;
  strokeColor: string;
  strokeWidth: number;
  baseFontSize: number;
  svgWidth: number;
}> = ({ tokens, fontFamily, strokeColor, strokeWidth, baseFontSize, svgWidth }) => {
  const svgHeight = Math.ceil(baseFontSize * 1.44);
  const cy = Math.round(baseFontSize * 1.03);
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
        fontSize={baseFontSize}
        stroke={strokeColor}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
        strokeLinecap="round"
        paintOrder="stroke fill"
      >
        {tokens.map((tok, i) => (
          <tspan key={`${tok.text}-${i}`} fontSize={tok.fontSize} fill={tok.fill}>
            {i > 0 ? ` ${tok.text}` : tok.text}
          </tspan>
        ))}
      </text>
    </svg>
  );
};

export const SmartCaptions: React.FC<{
  captions: CaptionCue[];
  styleCfg: StyleConfig;
  interstitials?: InterstitialSpec[];
  comicCards?: ComicCardSpec[];
  brand?: BrandSpec;
}> = ({ captions, styleCfg, interstitials = [], comicCards = [], brand }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const sec = frame / fps;

  if (!captions.length) return null;

  if (brand?.has_outro && sec >= brand.outro_start_s - 0.02) return null;
  if (comicCards.some((c) => sec >= c.start_s && sec < c.end_s)) return null;
  const activeInterstitial = interstitials.find((it) => sec >= it.start_s && sec < it.end_s);
  if (activeInterstitial?.type === 'color-block' || activeInterstitial?.hide_captions) return null;

  const activeCue =
    captions.find((c) => sec >= c.start_s && sec < c.end_s) ||
    (!brand?.has_outro && frame >= Math.max(0, durationInFrames - 3) ? captions[captions.length - 1] : undefined);

  if (!activeCue) return null;

  let cueScale = 1;
  let cueY = 0;

  if (!(activeCue.id === 1 && frame < 18)) {
    const startFrame = Math.round(activeCue.start_s * fps);
    const relFrame = Math.max(0, frame - startFrame);
    const cuePop = spring({
      frame: relFrame,
      fps,
      config: { damping: 22, stiffness: 320, mass: 0.7 },
    });
    cueScale = interpolate(cuePop, [0, 1], [0.95, 1.0]);
    cueY = interpolate(cuePop, [0, 1], [5, 0]);
  }

  const padX = styleCfg.safe_zone.symmetric_x_padding_px;
  const innerW = 1080 - padX * 2;
  const baseFont = styleCfg.typography.caption_font_size_px;
  const boostFactor = styleCfg.typography.emphasis_font_boost || 1.08;
  const primaryAccent = styleCfg.colors.accent;
  const secondaryAccent = styleCfg.colors.accent_secondary || primaryAccent;
  const activeEmphColor = activeCue.emphasis_secondary ? secondaryAccent : primaryAccent;
  const empClean = activeCue.emphasis_word ? normalizeToken(activeCue.emphasis_word) : '';

  const isSplitSeam = activeCue.placement === 'split-seam';
  const requestedMode = activeCue.mode || styleCfg.caption_mode;
  // Enforce style consistency: pill-box is strictly used on split-seam (unless campaign default itself is pill-box)
  const mode =
    requestedMode === 'pill-box' && !isSplitSeam && styleCfg.caption_mode !== 'pill-box'
      ? styleCfg.caption_mode
      : isSplitSeam
        ? 'pill-box'
        : requestedMode;

  const allTokens = activeCue.lines.flatMap((ln) => ln.split(' ').filter(Boolean));
  let activeWordIdx = -1;
  if (mode === 'active-word' || mode === 'dim-highlight' || mode === 'viral-3d-pop' || mode === 'cartoon-clean-bottom') {
    if (activeCue.words && activeCue.words.length > 0) {
      activeWordIdx = activeCue.words.findIndex((w) => sec >= w.start_s && sec < (w.end_s ?? activeCue.end_s));
      if (activeWordIdx === -1) {
        const passed = activeCue.words.filter((w) => sec >= (w.end_s ?? w.start_s)).length;
        activeWordIdx = Math.min(allTokens.length - 1, Math.max(0, passed));
      }
    } else if (allTokens.length > 0) {
      const progress = Math.max(
        0,
        Math.min(0.999, (sec - activeCue.start_s) / Math.max(0.1, activeCue.end_s - activeCue.start_s)),
      );
      activeWordIdx = Math.floor(progress * allTokens.length);
    }
  }

  let runningIdx = 0;
  const topY = isSplitSeam
    ? styleCfg.safe_zone.caption_y_split_seam_px ?? 960
    : mode === 'cartoon-clean-bottom'
      ? styleCfg.safe_zone.caption_y_px ?? 1530
      : mode === 'viral-3d-pop'
        ? styleCfg.safe_zone.caption_y_px ?? 1420
        : activeCue.lines.length > 1
          ? styleCfg.safe_zone.caption_y_multiline_px ?? styleCfg.safe_zone.caption_y_px - 36
          : styleCfg.safe_zone.caption_y_px;

  const seamOffset = isSplitSeam ? '-50%' : '0%';
  const isLightSurface = activeInterstitial?.type === 'editorial-pip';
  const formatWord = (raw: string): string =>
    styleCfg.typography.uppercase_captions === false ? raw : raw.toUpperCase();
  const backing = styleCfg.caption_backing;
  const useBacking = Boolean(!isLightSurface && backing?.enabled);

  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        width: '100%',
        paddingLeft: padX,
        paddingRight: padX,
        boxSizing: 'border-box',
        top: topY,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        textAlign: 'center',
        opacity: 1,
        transform: `translateY(${seamOffset}) translateY(${cueY.toFixed(2)}px) scale(${cueScale.toFixed(4)})`,
      }}
    >
      {mode === 'cartoon-clean-bottom' ? (
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            textAlign: 'center',
            gap: 4,
            maxWidth: 860,
          }}
        >
          {activeCue.lines.map((lineText, lineIdx) => {
            const wordsInLine = lineText.split(' ').filter(Boolean);
            const cleanSize = Math.min(46, Math.max(40, baseFont));
            const cleanStroke = Math.min(7, Math.max(5, styleCfg.typography.stroke_width_px || 6));
            return (
              <div
                key={`${activeCue.id}-cartoon-${lineIdx}`}
                style={{
                  width: '100%',
                  display: 'flex',
                  flexWrap: 'wrap',
                  justifyContent: 'center',
                  alignItems: 'baseline',
                  columnGap: 14,
                  rowGap: 4,
                }}
              >
                {wordsInLine.map((rawTok, wIdx) => {
                  const curIdx = runningIdx++;
                  const isSpoken = curIdx === activeWordIdx;
                  const wStart = activeCue.words?.[curIdx]?.start_s ?? activeCue.start_s;
                  const wSpring = spring({
                    frame: Math.max(0, frame - Math.round(wStart * fps)),
                    fps,
                    config: { damping: 18, stiffness: 320, mass: 0.6 },
                  });
                  const wScale = isSpoken ? interpolate(wSpring, [0, 1], [1.0, 1.06]) : 1.0;
                  return (
                    <span
                      key={`${rawTok}-${wIdx}`}
                      style={{
                        display: 'inline-block',
                        paddingLeft: 2,
                        paddingRight: 2,
                        fontFamily: styleCfg.typography.font_family,
                        fontSize: cleanSize,
                        fontWeight: 800,
                        lineHeight: 1.12,
                        letterSpacing: '-0.01em',
                        color: isSpoken ? primaryAccent || '#FDE047' : '#FFFFFF',
                        WebkitTextStroke: `${cleanStroke}px #000000`,
                        paintOrder: 'stroke fill',
                        textShadow: '0 3px 8px rgba(0, 0, 0, 0.55)',
                        transform: `scale(${wScale.toFixed(4)})`,
                      }}
                    >
                      {formatWord(rawTok)}
                    </span>
                  );
                })}
              </div>
            );
          })}
        </div>
      ) : mode === 'viral-3d-pop' ? (
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            textAlign: 'center',
            gap: 4,
            maxWidth: 920,
          }}
        >
          {activeCue.lines.map((lineText, lineIdx) => {
            const wordsInLine = lineText.split(' ').filter(Boolean);
            const popSize = Math.max(64, baseFont);
            return (
              <div
                key={`${activeCue.id}-3dpop-${lineIdx}`}
                style={{
                  width: '100%',
                  display: 'flex',
                  flexWrap: 'wrap',
                  justifyContent: 'center',
                  alignItems: 'baseline',
                  columnGap: 28,
                  rowGap: 8,
                }}
              >
                {wordsInLine.map((rawTok, wIdx) => {
                  const curIdx = runningIdx++;
                  const isSpoken = curIdx === activeWordIdx;
                  const isEmph = Boolean(empClean && normalizeToken(rawTok) === empClean);
                  const wStart = activeCue.words?.[curIdx]?.start_s ?? activeCue.start_s;
                  const wSpring = spring({
                    frame: Math.max(0, frame - Math.round(wStart * fps)),
                    fps,
                    config: { damping: 14, stiffness: 360, mass: 0.6 },
                  });
                  const wScale = isSpoken ? interpolate(wSpring, [0, 1], [1.0, 1.09]) : 1.0;
                  const highlight =
                    isSpoken || (isEmph && activeCue.emphasis_accent && curIdx <= Math.max(0, activeWordIdx));
                  return (
                    <span
                      key={`${rawTok}-${wIdx}`}
                      style={{
                        display: 'inline-block',
                        paddingLeft: 5,
                        paddingRight: 5,
                        fontFamily: styleCfg.typography.font_family,
                        fontSize: Math.min(64, popSize),
                        fontWeight: 900,
                        lineHeight: 1.08,
                        letterSpacing: '0.0em',
                        color: highlight ? activeEmphColor : '#FFFFFF',
                        WebkitTextStroke: `${Math.min(10, Math.max(8, styleCfg.typography.stroke_width_px))}px #000000`,
                        paintOrder: 'stroke fill',
                        textShadow: '0 5px 0 #000000',
                        transform: `scale(${wScale.toFixed(4)})`,
                      }}
                    >
                      {rawTok.toUpperCase()}
                    </span>
                  );
                })}
              </div>
            );
          })}
        </div>
      ) : mode === 'pill-box' ? (
        <div
          style={{
            backgroundColor: styleCfg.colors.pill_bg || primaryAccent,
            borderRadius: 16,
            padding: '10px 26px',
            boxShadow: '0 8px 24px rgba(0, 0, 0, 0.34)',
            display: 'inline-flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            textAlign: 'center',
          }}
        >
          {activeCue.lines.map((lineText, lineIdx) => (
            <div
              key={`${activeCue.id}-pill-${lineIdx}`}
              style={{
                fontFamily: styleCfg.typography.card_font_family || styleCfg.typography.font_family,
                fontSize: styleCfg.typography.caption_pill_font_size_px || Math.max(40, baseFont - 4),
                fontWeight: 900,
                lineHeight: 1.12,
                textAlign: 'center',
                color: styleCfg.colors.pill_text || styleCfg.colors.background,
                letterSpacing: '-0.015em',
              }}
            >
              {formatWord(lineText)}
            </div>
          ))}
        </div>
      ) : mode === 'dim-highlight' ? (
        <div
          style={{
            display: 'inline-flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            textAlign: 'center',
            gap: 2,
            maxWidth: innerW,
            backgroundColor: useBacking ? backing?.color || 'rgba(7, 32, 43, 0.72)' : 'transparent',
            borderRadius: useBacking ? backing?.border_radius_px ?? 14 : 0,
            padding: useBacking ? `${backing?.padding_y_px ?? 8}px ${backing?.padding_x_px ?? 20}px` : 0,
            border: useBacking ? '1px solid rgba(255, 255, 255, 0.12)' : 'none',
            boxShadow: useBacking ? '0 8px 24px rgba(0, 0, 0, 0.32)' : 'none',
          }}
        >
          {activeCue.lines.map((lineText, lineIdx) => {
            const wordsInLine = lineText.split(' ').filter(Boolean);
            return (
              <div
                key={`${activeCue.id}-dim-${lineIdx}`}
                style={{
                  width: '100%',
                  display: 'flex',
                  flexWrap: 'wrap',
                  justifyContent: 'center',
                  alignItems: 'baseline',
                  textAlign: 'center',
                  gap: '0 10px',
                  fontFamily: styleCfg.typography.card_font_family || styleCfg.typography.font_family,
                  fontSize: baseFont,
                  fontWeight: 900,
                  lineHeight: 1.08,
                  letterSpacing: '-0.02em',
                  textShadow: isLightSurface
                    ? 'none'
                    : '0 2px 4px rgba(0, 0, 0, 0.94), 0 4px 12px rgba(0, 0, 0, 0.84)',
                }}
              >
                {wordsInLine.map((rawTok, wIdx) => {
                  const curIdx = runningIdx++;
                  const isRevealed = curIdx <= activeWordIdx;
                  const isEmph = Boolean(empClean && normalizeToken(rawTok) === empClean);
                  const activeInk = isLightSurface
                    ? styleCfg.colors.ink_dark || '#07202B'
                    : activeCue.color || '#FFFFFF';
                  const mutedInk = isLightSurface
                    ? 'rgba(7, 32, 43, 0.56)'
                    : styleCfg.colors.text_muted || 'rgba(255, 255, 255, 0.74)';
                  const emphInk = isLightSurface ? styleCfg.colors.accent_secondary || activeInk : activeEmphColor;
                  const fillColor =
                    isEmph && activeCue.emphasis_accent ? emphInk : isRevealed ? activeInk : mutedInk;

                  return (
                    <span
                      key={`${rawTok}-${wIdx}`}
                      style={{
                        color: fillColor,
                        fontSize: isEmph ? Math.round(baseFont * boostFactor) : baseFont,
                      }}
                    >
                      {formatWord(rawTok)}
                    </span>
                  );
                })}
              </div>
            );
          })}
        </div>
      ) : mode === 'editorial-minimal' ? (
        <div
          style={{
            backgroundColor: 'rgba(11, 13, 16, 0.86)',
            border: '1px solid rgba(255, 255, 255, 0.14)',
            borderRadius: 12,
            padding: '10px 22px',
            display: 'inline-flex',
            flexDirection: 'column',
            alignItems: 'center',
            textAlign: 'center',
          }}
        >
          {activeCue.lines.map((lineText, lineIdx) => (
            <div
              key={`${activeCue.id}-ed-${lineIdx}`}
              style={{
                fontFamily: styleCfg.typography.card_font_family || styleCfg.typography.font_family,
                fontSize: baseFont - 4,
                fontWeight: 800,
                lineHeight: 1.2,
                textAlign: 'center',
              }}
            >
              {lineText.split(' ').map((tok, tIdx) => {
                const isEmph = Boolean(empClean && normalizeToken(tok) === empClean);
                return (
                  <span
                    key={`${tok}-${tIdx}`}
                    style={{
                      color: isEmph ? activeEmphColor : activeCue.color,
                      fontSize: isEmph ? Math.round((baseFont - 4) * boostFactor) : baseFont - 4,
                    }}
                  >
                    {tIdx > 0 ? ` ${tok}` : tok}
                  </span>
                );
              })}
            </div>
          ))}
        </div>
      ) : (
        activeCue.lines.map((lineText, lineIdx) => {
          const lineTokens = lineText.split(' ').map((rawTok) => {
            const curIdx = runningIdx++;
            const isEmphWord = Boolean(empClean && normalizeToken(rawTok) === empClean);
            const isSpoken = mode === 'active-word' && curIdx === activeWordIdx;
            const highlightAccent = isSpoken || (isEmphWord && activeCue.emphasis_accent);
            return {
              text: formatWord(rawTok),
              fill: highlightAccent ? activeEmphColor : activeCue.color,
              fontSize: isEmphWord || isSpoken ? Math.round(baseFont * boostFactor) : baseFont,
            };
          });
          return (
            <div
              key={`${activeCue.id}-${lineIdx}`}
              style={{
                width: '100%',
                display: 'flex',
                justifyContent: 'center',
                marginTop: lineIdx > 0 ? 2 : 0,
              }}
            >
              <StrokeLine
                tokens={lineTokens}
                fontFamily={styleCfg.typography.font_family}
                strokeColor={styleCfg.colors.stroke}
                strokeWidth={styleCfg.typography.stroke_width_px}
                baseFontSize={baseFont}
                svgWidth={innerW}
              />
            </div>
          );
        })
      )}

      {activeCue.emoji && mode !== 'cartoon-clean-bottom' ? (
        <div
          style={{
            marginTop: 8,
            padding: '4px 16px',
            borderRadius: 999,
            backgroundColor: 'rgba(11, 13, 16, 0.72)',
            fontSize: 44,
            lineHeight: 1.15,
            fontFamily: '"Segoe UI Emoji", "Apple Color Emoji", sans-serif',
          }}
        >
          {activeCue.emoji}
        </div>
      ) : null}
    </div>
  );
};
