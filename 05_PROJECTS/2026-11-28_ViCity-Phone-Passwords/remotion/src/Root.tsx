import React from 'react';
import { Composition } from 'remotion';
import { ViCityOverlay } from './ViCityOverlay';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="ViCityOverlay"
        component={ViCityOverlay}
        durationInFrames={1499}
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
