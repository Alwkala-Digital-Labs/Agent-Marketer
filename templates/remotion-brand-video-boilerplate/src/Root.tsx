import React from 'react';
import {Composition} from 'remotion';
import brand from '../brand.json';
import timeline from '../timeline.json';
import {BrandVideo} from './BrandVideo';
import {computeTotalDurationFrames} from './motion';

export const Root: React.FC = () => (
  <Composition
    id={timeline.composition_id}
    component={BrandVideo}
    durationInFrames={computeTotalDurationFrames(timeline.scenes, timeline.fps)}
    fps={timeline.fps}
    width={brand.canvas.width}
    height={brand.canvas.height}
    defaultProps={{showSafeZone: false}}
  />
);
