import React from 'react';
import {AbsoluteFill} from 'remotion';

export const SafeZoneGuide: React.FC<{
  show?: boolean;
  topPx: number;
  bottomPx: number;
  sidePx: number;
}> = ({show = false, topPx, bottomPx, sidePx}) => {
  if (!show) return null;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', zIndex: 999}}>
      <div
        style={{
          position: 'absolute',
          top: topPx,
          bottom: bottomPx,
          left: sidePx,
          right: sidePx,
          border: '3px dashed rgba(34, 197, 94, 0.85)',
        }}
      />
    </AbsoluteFill>
  );
};
