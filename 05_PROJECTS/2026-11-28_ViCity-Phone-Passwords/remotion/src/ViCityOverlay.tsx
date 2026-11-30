import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ACCENT_RED, CAPTION_CUES, CaptionCue, VICITY_COLOR } from './captions';

const EDITORIAL_BEZIER = Easing.bezier(0.16, 1, 0.3, 1);
const EXPO_IN_EXIT = Easing.bezier(0.7, 0, 0.84, 0);

const RoundedStrokeLine: React.FC<{
  text: string;
  color: string;
  fontSize: number;
  strokeWidth?: number;
  svgWidth?: number;
  emphasisWord?: string;
  emphasisAccent?: boolean;
}> = ({ text, color, fontSize, strokeWidth = 10, svgWidth = 752, emphasisWord, emphasisAccent }) => {
  const tokens = text.split(' ');
  const svgHeight = Math.ceil(fontSize * 1.44);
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
        fontFamily='"Arial Black", "Impact", "Inter", sans-serif'
        fontWeight={900}
        fontSize={fontSize}
        stroke="#000000"
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
        strokeLinecap="round"
        paintOrder="stroke fill"
        fill={color}
      >
        {tokens.map((tok, i) => {
          const clean = tok.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^A-Z0-9']/gi, '');
          const empClean = emphasisWord
            ? emphasisWord.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^A-Z0-9']/gi, '')
            : '';
          const isEmph = Boolean(empClean && clean === empClean);
          const spanFont = isEmph ? Math.round(fontSize * 1.15) : fontSize;
          const spanFill = isEmph && emphasisAccent ? ACCENT_RED : color;
          return (
            <tspan key={`${tok}-${i}`} fontSize={spanFont} fill={spanFill}>
              {i > 0 ? ` ${tok}` : tok}
            </tspan>
          );
        })}
      </text>
    </svg>
  );
};

export const ViCityOverlay: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sec = frame / fps;

  // 2-Line Hook Banner: full-width container (width: 100%, textAlign: center) -> exact center X = 540px
  const bannerIn = 11; // 0.37s -> cleanly settled by 0.50s
  const bannerOutStart = 104; // 3.47s
  const bannerOutEnd = 112; // 3.73s
  const showBanner = frame >= bannerIn && frame <= bannerOutEnd;

  const bannerSpring = spring({
    frame: Math.max(0, frame - bannerIn),
    fps,
    config: { damping: 24, stiffness: 280, mass: 0.75 },
  });

  const bannerExit =
    frame >= bannerOutStart
      ? interpolate(frame, [bannerOutStart, bannerOutEnd], [0, 1], {
          easing: EDITORIAL_BEZIER,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;

  const bannerOpacity = Math.min(1, bannerSpring * 1.6) * (1 - bannerExit);
  const bannerScale = interpolate(bannerSpring, [0, 1], [0.92, 1.0]) * interpolate(bannerExit, [0, 1], [1.0, 0.96]);
  const breathY = Math.sin((frame / fps) * 2.0) * 2.0;
  const bannerY = interpolate(bannerSpring, [0, 1], [18, 0]) + interpolate(bannerExit, [0, 1], [0, -14]) + breathY;

  // Progressive top-wall Relationship Card (12.16s -> 20.40s) inside open upper wall (G4-04: progressive mount + multi-property Expo In exit)
  const cardStartF = Math.round(12.16 * fps);
  const cardExitStartF = Math.round(20.06 * fps);
  const cardExitEndF = Math.round(20.40 * fps);
  const showCard = frame >= cardStartF && frame <= cardExitEndF;
  const cardSpring = spring({
    frame: Math.max(0, frame - cardStartF),
    fps,
    config: { damping: 24, stiffness: 240, mass: 0.85 },
  });
  const cardExit =
    frame >= cardExitStartF
      ? interpolate(frame, [cardExitStartF, cardExitEndF], [0, 1], {
          easing: EXPO_IN_EXIT,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;
  const cardOpacity = Math.min(1, cardSpring * 1.4) * (1 - cardExit);
  const cardScale = interpolate(cardSpring, [0, 1], [0.96, 1.0]) * interpolate(cardExit, [0, 1], [1.0, 0.96]);
  const cardTransY = interpolate(cardSpring, [0, 1], [16, 0]) + interpolate(cardExit, [0, 1], [0, -12]) + breathY * 0.6;

  const rules = [
    { num: '01', label: 'Dating — keep boundaries', triggerSec: 12.2 },
    { num: '02', label: 'Serious — share passwords', triggerSec: 16.56 },
  ];

  // Active caption cue: lookahead fallback only at very final frame
  const activeCue: CaptionCue | undefined =
    CAPTION_CUES.find((c) => sec >= c.startSec && sec < c.endSec) ||
    (frame >= 1495 ? CAPTION_CUES[CAPTION_CUES.length - 1] : undefined);

  let cueScale = 1;
  let cueY = 0;

  if (activeCue) {
    if (activeCue.id === 1 && frame < 18) {
      cueScale = 1;
      cueY = 0;
    } else {
      const startFrame = Math.round(activeCue.startSec * fps);
      const relFrame = Math.max(0, frame - startFrame);
      const cuePop = spring({
        frame: relFrame,
        fps,
        config: { damping: 22, stiffness: 320, mass: 0.7 },
      });
      cueScale = interpolate(cuePop, [0, 1], [0.95, 1.0]);
      cueY = interpolate(cuePop, [0, 1], [5, 0]);
    }
  }

  return (
    <div
      style={{
        width: 1080,
        height: 1920,
        position: 'relative',
        backgroundColor: 'transparent',
        overflow: 'hidden',
      }}
    >
      {showBanner ? (
        <div
          style={{
            position: 'absolute',
            left: 0,
            width: '100%',
            paddingLeft: 164,
            paddingRight: 164,
            boxSizing: 'border-box',
            top: 285,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            textAlign: 'center',
            opacity: bannerOpacity,
            transform: `translateY(${bannerY.toFixed(2)}px) scale(${bannerScale.toFixed(4)})`,
          }}
        >
          <RoundedStrokeLine text="WOULD YOU SHARE" color={VICITY_COLOR} fontSize={48} strokeWidth={10} svgWidth={752} />
          <div style={{ marginTop: 2 }}>
            <RoundedStrokeLine text="PHONE PASSWORDS?" color={ACCENT_RED} fontSize={48} strokeWidth={10} svgWidth={752} />
          </div>
        </div>
      ) : null}

      {showCard ? (
        <div
          style={{
            position: 'absolute',
            left: 72,
            width: 580,
            top: 235,
            padding: '16px 22px',
            borderRadius: 14,
            backgroundColor: 'rgba(15, 18, 24, 0.90)',
            border: '1px solid rgba(255, 255, 255, 0.16)',
            boxShadow: '0 10px 26px rgba(0, 0, 0, 0.45)',
            opacity: cardOpacity,
            transform: `translateY(${cardTransY.toFixed(2)}px) scale(${cardScale.toFixed(4)})`,
          }}
        >
          <div
            style={{
              fontFamily: '"Arial", sans-serif',
              fontSize: 20,
              fontWeight: 700,
              color: '#CBD5E1',
              marginBottom: 8,
              letterSpacing: '0.04em',
            }}
          >
            Relationship rule:
          </div>
          {rules.map((item) => {
            const pStart = Math.round(item.triggerSec * fps);
            if (frame < pStart) return null;
            const pSpring = spring({ frame: frame - pStart, fps, config: { damping: 22, stiffness: 260, mass: 0.8 } });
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
                    fontFamily: '"Consolas", monospace',
                    fontSize: 22,
                    fontWeight: 700,
                    color: ACCENT_RED,
                  }}
                >
                  {item.num}
                </span>
                <span
                  style={{
                    fontFamily: '"Arial", sans-serif',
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
      ) : null}

      {activeCue ? (
        <div
          style={{
            position: 'absolute',
            left: 0,
            width: '100%',
            paddingLeft: 164,
            paddingRight: 164,
            boxSizing: 'border-box',
            top: activeCue.lines.length > 1 ? 1190 : 1220,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            textAlign: 'center',
            opacity: 1,
            transform: `translateY(${cueY.toFixed(2)}px) scale(${cueScale.toFixed(4)})`,
          }}
        >
          {activeCue.lines.map((lineText, idx) => (
            <div key={`${activeCue.id}-${idx}`} style={{ width: '100%', display: 'flex', justifyContent: 'center', marginTop: idx > 0 ? 2 : 0 }}>
              <RoundedStrokeLine
                text={lineText}
                color={activeCue.color}
                fontSize={44}
                strokeWidth={10}
                svgWidth={752}
                emphasisWord={activeCue.emphasisWord}
                emphasisAccent={activeCue.emphasisAccent}
              />
            </div>
          ))}
          {activeCue.emoji ? (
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
      ) : null}
    </div>
  );
};
