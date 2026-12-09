import React from 'react';
import { BrandOutroAndWatermark } from './components/BrandOutroAndWatermark';
import { ChevronListCallout } from './components/ChevronListCallout';
import { ComicImpactCard } from './components/ComicImpactCard';
import { HookBanner } from './components/HookBanner';
import { InterstitialScene } from './components/InterstitialScene';
import { ProgressCard } from './components/ProgressCard';
import { QuoteReceiptCard } from './components/QuoteReceiptCard';
import { SmartCaptions } from './components/SmartCaptions';
import { SpeakerLowerThird } from './components/SpeakerLowerThird';
import { StatCallout } from './components/StatCallout';
import { ResolvedClipSpec } from './types';

export const UniversalOverlay: React.FC<ResolvedClipSpec> = (props) => {
  const {
    width,
    height,
    style,
    banner,
    captions,
    cards,
    lower_thirds,
    interstitials,
    chevron_lists,
    comic_cards,
    brand,
  } = props;

  return (
    <div
      style={{
        width,
        height,
        position: 'relative',
        backgroundColor: 'transparent',
        overflow: 'hidden',
      }}
    >
      <ComicImpactCard cards={comic_cards} />

      <InterstitialScene interstitials={interstitials} styleCfg={style} />

      <HookBanner banner={banner} styleCfg={style} />

      <SpeakerLowerThird lowerThirds={lower_thirds} styleCfg={style} />

      <ChevronListCallout lists={chevron_lists} styleCfg={style} />

      {(cards || []).map((card, idx) => {
        if (card.type === 'progress') {
          return <ProgressCard key={`card-${idx}`} card={card} styleCfg={style} />;
        }
        if (card.type === 'quote') {
          return <QuoteReceiptCard key={`card-${idx}`} card={card} styleCfg={style} />;
        }
        if (card.type === 'stat') {
          return <StatCallout key={`card-${idx}`} card={card} styleCfg={style} />;
        }
        return null;
      })}

      <SmartCaptions
        captions={captions}
        styleCfg={style}
        interstitials={interstitials}
        comicCards={comic_cards}
        brand={brand}
      />

      <BrandOutroAndWatermark brand={brand} styleCfg={style} interstitials={interstitials} />
    </div>
  );
};
