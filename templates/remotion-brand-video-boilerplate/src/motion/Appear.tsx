import React from 'react';
import {Interactive, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {CLAMP, EASE_ENTER, EASE_EXIT} from './timing';

export type AppearProps = {
  children: React.ReactNode;
  name?: string;
  delay?: number;
  enterDuration?: number;
  exitDuration?: number;
  offsetY?: number;
  fromScale?: number;
};

export const Appear: React.FC<AppearProps> = ({
  children,
  name = 'Appear',
  delay = 0,
  enterDuration = 0.4,
  exitDuration = 0.25,
  offsetY = 56,
  fromScale = 0.9,
}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const start = delay * fps;
  const enterEnd = start + enterDuration * fps;
  const exitStart = Math.max(enterEnd, durationInFrames - exitDuration * fps);

  return (
    <Interactive.Div
      name={name}
      style={{
        opacity:
          interpolate(frame, [start, start + 0.28 * fps], [0, 1], CLAMP) *
          interpolate(frame, [exitStart, durationInFrames], [1, 0], {
            ...CLAMP,
            easing: EASE_EXIT,
          }),
        translate: interpolate(frame, [start, enterEnd], [`0px ${offsetY}px`, '0px 0px'], {
          ...CLAMP,
          easing: EASE_ENTER,
        }),
        scale: interpolate(frame, [start, enterEnd], [fromScale, 1], {
          ...CLAMP,
          easing: EASE_ENTER,
          output: 'perceptual-scale',
        }),
      }}
    >
      {children}
    </Interactive.Div>
  );
};
