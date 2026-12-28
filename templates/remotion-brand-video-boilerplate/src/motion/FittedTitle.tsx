import React from 'react';
import {fitText} from '@remotion/layout-utils';

export type FittedTitleProps = {
  text: string;
  fontFamily: string;
  withinWidth: number;
  fontWeight?: '700' | '800' | '900';
  maxFontSize?: number;
  minFontSize?: number;
  color?: string;
  fontsReady?: boolean;
};

export const FittedTitle: React.FC<FittedTitleProps> = ({
  text,
  fontFamily,
  withinWidth,
  fontWeight = '900',
  maxFontSize = 120,
  minFontSize = 40,
  color = '#FFFFFF',
  fontsReady = true,
}) => {
  if (!fontsReady) return null;

  const {fontSize} = fitText({
    text,
    withinWidth: Math.max(120, withinWidth),
    fontFamily,
    fontWeight,
    validateFontIsLoaded: true,
  });

  const clampedSize = Math.max(minFontSize, Math.min(fontSize, maxFontSize));

  return (
    <div
      dir="rtl"
      style={{
        fontFamily,
        fontWeight: Number(fontWeight),
        fontSize: clampedSize,
        letterSpacing: 0,
        lineHeight: 1.45,
        textAlign: 'center',
        whiteSpace: 'nowrap',
        color,
      }}
    >
      {text}
    </div>
  );
};
