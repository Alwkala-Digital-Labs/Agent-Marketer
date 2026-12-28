import React, {useMemo} from 'react';
import {AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {createTikTokStyleCaptions, type Caption, type TikTokPage} from '@remotion/captions';
import {CLAMP} from './timing';

export type SafeAreaMargins = {
  topPx: number;
  bottomPx: number;
  sidePx: number;
};

export type TikTokCaptionsProps = {
  captions: Caption[];
  fontFamily: string;
  fontSize?: number;
  activeColor?: string;
  textColor?: string;
  combineWithinMs?: number;
  safeArea?: SafeAreaMargins;
};

const CaptionPage: React.FC<{
  page: TikTokPage;
  fontFamily: string;
  fontSize: number;
  activeColor: string;
  textColor: string;
  safeArea: SafeAreaMargins;
}> = ({page, fontFamily, fontSize, activeColor, textColor, safeArea}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ms = page.startMs + (frame / fps) * 1000;

  return (
    <AbsoluteFill
      style={{
        padding: `${safeArea.topPx}px ${safeArea.sidePx}px ${safeArea.bottomPx}px`,
        justifyContent: 'flex-end',
        pointerEvents: 'none',
      }}
    >
      <div
        dir="rtl"
        style={{
          fontFamily,
          fontSize: Math.max(40, fontSize),
          fontWeight: 900,
          letterSpacing: 0,
          lineHeight: 1.5,
          textAlign: 'center',
          whiteSpace: 'pre-wrap',
          color: textColor,
          textShadow: '0 4px 16px rgba(0,0,0,0.85)',
          scale: interpolate(frame, [0, 0.15 * fps], [0.88, 1], {
            ...CLAMP,
            output: 'perceptual-scale',
          }),
        }}
      >
        {page.tokens.map((token) => (
          <span
            key={token.fromMs}
            style={{
              color: ms >= token.fromMs && ms < token.toMs ? activeColor : undefined,
            }}
          >
            {token.text}
          </span>
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const TikTokCaptions: React.FC<TikTokCaptionsProps> = ({
  captions,
  fontFamily,
  fontSize = 66,
  activeColor = '#FFE600',
  textColor = '#FFFFFF',
  combineWithinMs = 1200,
  safeArea = {topPx: 270, bottomPx: 672, sidePx: 65},
}) => {
  const {fps} = useVideoConfig();
  const {pages} = useMemo(
    () =>
      createTikTokStyleCaptions({
        captions,
        combineTokensWithinMilliseconds: combineWithinMs,
      }),
    [captions, combineWithinMs],
  );

  if (captions.length === 0) return null;

  return (
    <>
      {pages.map((page) => (
        <Sequence
          key={page.startMs}
          from={Math.round((page.startMs / 1000) * fps)}
          durationInFrames={Math.max(1, Math.round((page.durationMs / 1000) * fps))}
          premountFor={fps}
        >
          <CaptionPage
            page={page}
            fontFamily={fontFamily}
            fontSize={fontSize}
            activeColor={activeColor}
            textColor={textColor}
            safeArea={safeArea}
          />
        </Sequence>
      ))}
    </>
  );
};
