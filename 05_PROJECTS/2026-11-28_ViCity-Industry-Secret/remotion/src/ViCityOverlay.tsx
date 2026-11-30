import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ACCENT_RED, CAPTION_CUES, CaptionCue, VICITY_COLOR } from './captions';

const EDITORIAL_BEZIER = Easing.bezier(0.16, 1, 0.3, 1);

const RoundedStrokeLine: React.FC<{
  text: string;
  color: string;
  fontSize: number;
  strokeWidth?: number;
  width?: number;
  emphasisWord?: string;
  emphasisAccent?: boolean;
}> = ({ text, color, fontSize, strokeWidth = 10, width = 816, emphasisWord, emphasisAccent }) => {
  const tokens = text.split(' ');
  const svgHeight = Math.ceil(fontSize * 1.48);
  const cy = Math.round(fontSize * 1.05);

  return (
    <svg width={width} height={svgHeight} viewBox={`0 0 ${width} ${svgHeight}`} style={{ display: 'block', overflow: 'visible' }}>
      <text
        x={width / 2}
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
          const clean = tok.replace(/[^A-Z0-9']/gi, '');
          const isEmph = Boolean(emphasisWord && clean === emphasisWord);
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

  // 2-Line Hook Banner (DEF-02): enters at frame 11 (0.37s) so visible at 0.50s, strictly 2 lines, top empty wall (y=285)
  const bannerIn = 11;
  const bannerOutStart = 98;
  const bannerOutEnd = 106;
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
  const breathY = Math.sin((frame / fps) * 2.0) * 2.2;
  const bannerY = interpolate(bannerSpring, [0, 1], [18, 0]) + interpolate(bannerExit, [0, 1], [0, -14]) + breathY;

  // Mid-Clip Re-Hook Evidence Card (DEF-06): 14.35s -> 20.33s inside open upper studio wall (left 72..690, top 240..445)
  const cardStartF = Math.round(14.35 * fps);
  const cardExitStartF = Math.round(20.0 * fps);
  const cardExitEndF = Math.round(20.33 * fps);
  const showPillarCard = frame >= cardStartF && frame <= cardExitEndF;
  const cardSpring = spring({
    frame: Math.max(0, frame - cardStartF),
    fps,
    config: { damping: 24, stiffness: 240, mass: 0.85 },
  });
  const cardExit =
    frame >= cardExitStartF
      ? interpolate(frame, [cardExitStartF, cardExitEndF], [0, 1], {
          easing: EDITORIAL_BEZIER,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;

  const pillars = [
    { num: '01', label: 'The product must be strong', triggerSec: 14.49 },
    { num: '02', label: 'Gotta be dope & real', triggerSec: 15.55 },
    { num: '03', label: 'People have to connect', triggerSec: 18.17 },
  ];

  // Verbatim Caption Cue (DEF-03, DEF-04, DEF-05): instant full opacity=1 (no ghost fade), micro-pop scale/Y
  const activeCue: CaptionCue | undefined =
    CAPTION_CUES.find((c) => sec >= c.startSec && sec < c.endSec) ||
    (frame >= 886 ? CAPTION_CUES[CAPTION_CUES.length - 1] : undefined);

  let cueScale = 1;
  let cueY = 0;

  if (activeCue) {
    if (activeCue.id === 1 && frame < 19) {
      // Frame 0.00s already settled & crisp for Mute-Test opening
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
      cueScale = interpolate(cuePop, [0, 1], [0.94, 1.0]);
      cueY = interpolate(cuePop, [0, 1], [6, 0]);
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
            left: 72,
            width: 816,
            top: 285,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            opacity: bannerOpacity,
            transform: `translateY(${bannerY.toFixed(2)}px) scale(${bannerScale.toFixed(4)})`,
          }}
        >
          <RoundedStrokeLine text="ONE INDUSTRY SECRET" color={VICITY_COLOR} fontSize={48} strokeWidth={10} width={816} />
          <div style={{ marginTop: 2 }}>
            <RoundedStrokeLine text="NOBODY TELLS ARTISTS" color={ACCENT_RED} fontSize={48} strokeWidth={10} width={816} />
          </div>
        </div>
      ) : null}

      {showPillarCard ? (
        <div
          style={{
            position: 'absolute',
            left: 72,
            width: 640,
            top: 255,
            padding: '18px 22px',
            borderRadius: 14,
            backgroundColor: 'rgba(15, 18, 24, 0.90)',
            border: '1px solid rgba(255, 255, 255, 0.16)',
            boxShadow: '0 10px 26px rgba(0, 0, 0, 0.45)',
            opacity: Math.min(1, cardSpring * 1.4) * (1 - cardExit),
            transform: `translateY(${(interpolate(cardSpring, [0, 1], [16, 0]) + breathY * 0.6).toFixed(2)}px)`,
          }}
        >
          <div
            style={{
              fontFamily: '"Arial", sans-serif',
              fontSize: 20,
              fontWeight: 700,
              color: '#9CA3AF',
              marginBottom: 10,
              letterSpacing: '0.04em',
            }}
          >
            Budget is useless without:
          </div>
          {pillars.map((item) => {
            const pStart = Math.round(item.triggerSec * fps);
            const pActive = frame >= pStart;
            const pSpring = pActive
              ? spring({ frame: frame - pStart, fps, config: { damping: 22, stiffness: 260, mass: 0.8 } })
              : 0;
            return (
              <div
                key={item.num}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 12,
                  marginTop: 8,
                  opacity: pActive ? Math.max(0.4, pSpring) : 0.22,
                  transform: `translateX(${interpolate(pSpring, [0, 1], [12, 0]).toFixed(1)}px)`,
                }}
              >
                <span
                  style={{
                    fontFamily: '"Consolas", monospace',
                    fontSize: 22,
                    fontWeight: 700,
                    color: pActive ? ACCENT_RED : '#6B7280',
                  }}
                >
                  {item.num}
                </span>
                <span
                  style={{
                    fontFamily: '"Arial", sans-serif',
                    fontSize: 28,
                    fontWeight: 700,
                    color: pActive ? '#FFFFFF' : '#9CA3AF',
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
            left: 72,
            width: 816,
            top: 1220,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            opacity: 1,
            transform: `translateY(${cueY.toFixed(2)}px) scale(${cueScale.toFixed(4)})`,
          }}
        >
          <RoundedStrokeLine
            text={activeCue.text}
            color={activeCue.color}
            fontSize={46}
            strokeWidth={10}
            width={816}
            emphasisWord={activeCue.emphasisWord}
            emphasisAccent={activeCue.emphasisAccent}
          />
          {activeCue.emoji ? (
            <div
              style={{
                marginTop: 8,
                padding: '4px 16px',
                borderRadius: 999,
                backgroundColor: 'rgba(11, 13, 16, 0.72)',
                fontSize: 48,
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
