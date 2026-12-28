import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {CLAMP, SPRING_POP} from './timing';

// Group consecutive Latin/numeric phrases into one BiDi unit so word order never flips in RTL.
export const toBiDiUnits = (text: string): string[] =>
  text.match(/[A-Za-z0-9][\w'.+#-]*(?:\s+[A-Za-z0-9][\w'.+#-]*)*|\S+/g) ?? [];

export type WordRevealProps = {
  text: string;
  fontFamily: string;
  fontSize?: number;
  fontWeight?: number;
  color?: string;
  highlight?: string;
  highlightColor?: string;
  staggerSeconds?: number;
  instantFirstFrame?: boolean;
};

export const WordReveal: React.FC<WordRevealProps> = ({
  text,
  fontFamily,
  fontSize = 84,
  fontWeight = 900,
  color = '#FFFFFF',
  highlight,
  highlightColor,
  staggerSeconds = 0.08,
  instantFirstFrame = false,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const units = toBiDiUnits(text);

  return (
    <div
      dir="rtl"
      style={{
        fontFamily,
        fontSize,
        fontWeight,
        letterSpacing: 0,
        lineHeight: 1.5,
        textAlign: 'center',
        color,
      }}
    >
      {units.map((unit, i) => {
        const raw = instantFirstFrame && frame === 0
          ? 1
          : spring({
              frame: frame - i * staggerSeconds * fps,
              fps,
              config: SPRING_POP,
            });
        const isHit = Boolean(highlight && unit.includes(highlight));
        return (
          <React.Fragment key={`${unit}-${i}`}>
            <span
              dir="auto"
              style={{
                display: 'inline-block',
                color: isHit && highlightColor ? highlightColor : undefined,
                opacity: interpolate(raw, [0, 1], [0, 1], CLAMP),
                scale: interpolate(raw, [0, 1], [0.65, 1], {
                  ...CLAMP,
                  output: 'perceptual-scale',
                }),
                translate: interpolate(raw, [0, 1], ['0px 36px', '0px 0px'], CLAMP),
              }}
            >
              {unit}
            </span>{' '}
          </React.Fragment>
        );
      })}
    </div>
  );
};
