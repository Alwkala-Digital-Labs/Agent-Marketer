import {Easing} from 'remotion';

export const CLAMP = {
  extrapolateLeft: 'clamp',
  extrapolateRight: 'clamp',
} as const;

export const EASE_ENTER = Easing.bezier(0.16, 1, 0.3, 1);
export const EASE_EXIT = Easing.in(Easing.cubic);
export const SPRING_POP = {damping: 12, mass: 0.6} as const;
export const SPRING_SMOOTH = {damping: 200} as const;

export const sec = (seconds: number, fps: number): number => Math.round(seconds * fps);

export type FrameOrSecondTiming = {
  duration_frames?: number;
  duration_seconds?: number;
};

export type TransitionSpec = {
  type?: string;
  duration_frames?: number;
  duration_seconds?: number;
};

export type SceneLike = FrameOrSecondTiming & {
  transition_in?: TransitionSpec;
  transition_out?: TransitionSpec;
};

export const resolveFrames = (
  fps: number,
  frames?: number,
  seconds?: number,
  fallbackFrames = 0,
): number => {
  if (typeof seconds === 'number' && Number.isFinite(seconds)) {
    return Math.max(0, sec(seconds, fps));
  }
  if (typeof frames === 'number' && Number.isFinite(frames)) {
    return Math.max(0, Math.round(frames));
  }
  return fallbackFrames;
};

export const getSceneDurationFrames = (scene: SceneLike, fps: number): number =>
  Math.max(1, resolveFrames(fps, scene.duration_frames, scene.duration_seconds, fps));

export const getTransitionDurationFrames = (
  transition: TransitionSpec | undefined,
  fps: number,
): number => {
  if (!transition || !transition.type || transition.type === 'cut' || transition.type === 'none') {
    return 0;
  }
  return resolveFrames(fps, transition.duration_frames, transition.duration_seconds, sec(0.3, fps));
};

export const computeTotalDurationFrames = (scenes: readonly SceneLike[], fps: number): number => {
  if (scenes.length === 0) return fps;
  let total = scenes.reduce((sum, scene) => sum + getSceneDurationFrames(scene, fps), 0);
  for (let i = 1; i < scenes.length; i++) {
    const incoming = getTransitionDurationFrames(scenes[i].transition_in, fps);
    const outgoing = getTransitionDurationFrames(scenes[i - 1].transition_out, fps);
    const overlap = incoming > 0 ? incoming : outgoing;
    const maxAllowed = Math.min(
      getSceneDurationFrames(scenes[i - 1], fps),
      getSceneDurationFrames(scenes[i], fps),
    );
    total -= Math.min(overlap, Math.max(0, maxAllowed - 1));
  }
  return Math.max(1, total);
};
