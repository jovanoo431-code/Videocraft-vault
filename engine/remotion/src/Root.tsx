import React from 'react';
import { Composition } from 'remotion';
import { DEFAULT_CLIP_SPEC, ResolvedClipSpec } from './types';
import { UniversalOverlay } from './UniversalOverlay';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="UniversalOverlay"
        component={UniversalOverlay}
        durationInFrames={DEFAULT_CLIP_SPEC.duration_frames}
        fps={DEFAULT_CLIP_SPEC.fps}
        width={DEFAULT_CLIP_SPEC.width}
        height={DEFAULT_CLIP_SPEC.height}
        defaultProps={DEFAULT_CLIP_SPEC}
        calculateMetadata={({ props }) => {
          return {
            durationInFrames: Math.max(1, props.duration_frames || 30),
            fps: props.fps || 30,
            width: props.width || 1080,
            height: props.height || 1920,
          };
        }}
      />
    </>
  );
};
