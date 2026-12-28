import React from 'react';
import {Audio, Video} from '@remotion/media';
import type {Caption} from '@remotion/captions';
import {TransitionSeries, linearTiming} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';
import {
  AbsoluteFill,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import brand from '../brand.json';
import assets from '../assets.json';
import timeline from '../timeline.json';
import {
  CLAMP,
  EASE_ENTER,
  SafeZoneGuide,
  TikTokCaptions,
  WordReveal,
  getSceneDurationFrames,
  getTransitionDurationFrames,
  resolveFrames,
  useBrandFonts,
} from './motion';

type Asset = {id: string; kind: string; path: string};
type OverlayData = (typeof timeline.scenes)[number]['overlays'][number];
type SceneData = (typeof timeline.scenes)[number] & {duration_seconds?: number};
type AudioCue = (typeof timeline.audio)[number];
type BrandVideoProps = {showSafeZone?: boolean};

const byId = (id: string): Asset => {
  const found = assets.assets.find((item) => item.id === id);
  if (!found) {
    throw new Error(`Asset id not found: ${id}`);
  }
  return found;
};

const assetUrl = (id: string): string => staticFile(byId(id).path);

const getSafeAreaPx = () => {
  const safe = brand.visual_guidance.safe_area;
  return {
    topPx: Math.round(safe.top * brand.canvas.height),
    bottomPx: Math.round(safe.bottom * brand.canvas.height),
    sidePx: Math.round(Math.max(safe.left, safe.right) * brand.canvas.width),
  };
};

const Overlay: React.FC<{item: OverlayData}> = ({item}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const progress = interpolate(frame, [0, 0.35 * fps], [0, 1], {
    ...CLAMP,
    easing: EASE_ENTER,
  });

  return (
    <Img
      src={assetUrl(item.asset_id)}
      style={{
        position: 'absolute',
        left: `${item.x * 100}%`,
        top: `${item.y * 100}%`,
        width: `${item.width * 100}%`,
        height: 'auto',
        opacity: item.enter === 'fade' ? progress : 1,
        scale:
          item.enter === 'pop'
            ? interpolate(frame, [0, 0.35 * fps], [0.6, 1], {
                ...CLAMP,
                easing: EASE_ENTER,
                output: 'perceptual-scale',
              })
            : 1,
        translate:
          item.enter === 'fade-up'
            ? interpolate(frame, [0, 0.35 * fps], ['0px 32px', '0px 0px'], {
                ...CLAMP,
                easing: EASE_ENTER,
              })
            : '0px 0px',
        clipPath: item.enter === 'wipe' ? `inset(0 ${(1 - progress) * 100}% 0 0)` : 'none',
      }}
    />
  );
};

const MusicCue: React.FC<{cue: AudioCue}> = ({cue}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const absFrame = frame + cue.start_frame;
  const ramp = Math.max(1, Math.round(0.2 * fps));

  let duckFactor = 1;
  if (cue.duck_under_voice && timeline.voiceover.enabled) {
    for (const voice of timeline.voiceover.cues) {
      const start = voice.start_frame;
      const end = voice.start_frame + voice.duration_frames;
      if (absFrame >= start - ramp && absFrame <= end + ramp) {
        const down = interpolate(absFrame, [start - ramp, start], [1, 0.28], CLAMP);
        const up = interpolate(absFrame, [end, end + ramp], [0.28, 1], CLAMP);
        duckFactor = Math.min(duckFactor, absFrame < end ? down : up);
      }
    }
  }

  return <Audio src={assetUrl(cue.asset_id)} volume={cue.gain * duckFactor} />;
};

const Scene: React.FC<{scene: SceneData; index: number; isFirst: boolean}> = ({
  scene,
  index,
  isFirst,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sceneFrames = getSceneDurationFrames(scene, fps);
  const motion = scene.video.motion;
  const title = scene.title;
  const titleStart = resolveFrames(fps, title.start_frame, undefined, 0);
  const titleEnter = Math.max(1, resolveFrames(fps, title.enter_frames, undefined, Math.round(0.35 * fps)));
  const titleExit = resolveFrames(fps, title.exit_frame, undefined, sceneFrames);
  const hookAtZero = isFirst && titleStart === 0;

  const titleOpacity = hookAtZero
    ? interpolate(frame, [titleExit, sceneFrames], [1, 0], CLAMP)
    : interpolate(frame, [titleStart, titleStart + 0.15 * fps, titleExit, sceneFrames], [0, 1, 1, 0], CLAMP);

  const titleTranslate = hookAtZero
    ? '0px 0px'
    : interpolate(frame, [titleStart, titleStart + titleEnter], ['0px 56px', '0px 0px'], {
        ...CLAMP,
        easing: EASE_ENTER,
      });

  const ramps = [...scene.video.speed_ramp].sort((a, b) => a.start_frame - b.start_frame);
  const segments: Array<{start: number; end: number; rate: number}> = [];
  let cursor = 0;
  for (const ramp of ramps) {
    const start = Math.max(cursor, Math.min(sceneFrames, ramp.start_frame));
    const end = Math.max(start, Math.min(sceneFrames, ramp.end_frame));
    if (start > cursor) segments.push({start: cursor, end: start, rate: scene.video.playback_rate});
    if (end > start) segments.push({start, end, rate: ramp.playback_rate});
    cursor = end;
  }
  if (cursor < sceneFrames) {
    segments.push({start: cursor, end: sceneFrames, rate: scene.video.playback_rate});
  }

  let mediaSeconds = 0;
  const videoSegments = segments.map((segment) => {
    const trim = scene.video.trim_start_seconds + mediaSeconds;
    mediaSeconds += ((segment.end - segment.start) / fps) * segment.rate;
    return {...segment, trim};
  });

  const safe = brand.visual_guidance.safe_area;
  const minTextPx = 40;
  const titlePx = Math.max(minTextPx, brand.typography.title_size_px);
  const kickerPx = Math.max(minTextPx, brand.typography.kicker_size_px);

  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: brand.palette.primary}} data-scene-index={index}>
      {videoSegments.map((segment) => (
        <Sequence
          key={`${scene.id}-video-${segment.start}`}
          from={segment.start}
          durationInFrames={Math.max(1, segment.end - segment.start)}
          premountFor={fps}
        >
          <Video
            src={assetUrl(scene.video.asset_id)}
            trimBefore={segment.trim}
            playbackRate={segment.rate}
            muted
            volume={0}
            style={{
              width: '100%',
              height: '100%',
              objectFit: scene.video.fit as React.CSSProperties['objectFit'],
              scale: interpolate(frame, [0, sceneFrames], [motion.zoom_from, motion.zoom_to], {
                ...CLAMP,
                output: 'perceptual-scale',
              }),
              filter: `saturate(${scene.video.grade.saturation}) contrast(${scene.video.grade.contrast})`,
            }}
          />
        </Sequence>
      ))}

      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, ${brand.palette.primary}88 0%, transparent 34%, transparent 60%, ${brand.palette.primary}aa 100%)`,
          pointerEvents: 'none',
        }}
      />

      <div
        style={{
          position: 'absolute',
          top: `${Math.max(safe.top, brand.visual_guidance.title_top) * 100}%`,
          left: `${safe.left * 100}%`,
          right: `${safe.right * 100}%`,
          textAlign: 'center',
          direction: 'rtl',
          opacity: titleOpacity,
          translate: titleTranslate,
          fontFamily: `'${brand.typography.display_family}', ${brand.typography.fallback}`,
          letterSpacing: 0,
        }}
      >
        {title.eyebrow ? (
          <div
            style={{
              display: 'inline-block',
              padding: '8px 26px',
              borderRadius: 999,
              backgroundColor: brand.palette.accent,
              color: brand.palette.text_on_primary,
              fontSize: kickerPx,
              fontWeight: 700,
              letterSpacing: 0,
              lineHeight: 1.4,
            }}
          >
            {title.eyebrow}
          </div>
        ) : null}
        <div
          style={{
            marginTop: 18,
            padding: '18px 28px',
            borderRadius: 28,
            backgroundColor: brand.palette.secondary,
            boxShadow: `0 12px 0 ${brand.palette.accent}`,
          }}
        >
          <WordReveal
            text={title.text}
            fontFamily={`'${brand.typography.display_family}', ${brand.typography.fallback}`}
            fontSize={titlePx}
            color={brand.palette.text_on_secondary}
            highlight={title.emphasis}
            highlightColor={brand.palette.accent}
            instantFirstFrame={hookAtZero}
          />
        </div>
      </div>

      {scene.overlays.map((overlay, idx) => (
        <Sequence
          key={`${scene.id}-${overlay.asset_id}-${idx}`}
          from={overlay.start_frame}
          durationInFrames={Math.max(1, overlay.end_frame - overlay.start_frame)}
          premountFor={fps}
        >
          <Overlay item={overlay} />
        </Sequence>
      ))}

      {scene.audio_cues.map((cue) => (
        <Sequence
          key={`${scene.id}-${cue.asset_id}-${cue.start_frame}`}
          from={cue.start_frame}
          durationInFrames={Math.max(1, cue.duration_frames)}
          premountFor={fps}
        >
          <Audio src={assetUrl(cue.asset_id)} volume={cue.gain} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

const renderTransition = (type: string, durationInFrames: number, key: string): React.ReactNode => {
  const timing = linearTiming({durationInFrames});
  if (type === 'fade' || type === 'flash') {
    return <TransitionSeries.Transition key={key} presentation={fade()} timing={timing} />;
  }
  if (type === 'wipe') {
    return <TransitionSeries.Transition key={key} presentation={wipe({direction: 'from-left'})} timing={timing} />;
  }
  return <TransitionSeries.Transition key={key} presentation={slide({direction: 'from-left'})} timing={timing} />;
};

export const BrandVideo: React.FC<BrandVideoProps> = ({showSafeZone = false}) => {
  const {fps} = useVideoConfig();
  useBrandFonts(brand.typography);

  const safeArea = getSafeAreaPx();
  const captions = ((timeline as {captions?: Caption[]}).captions ?? []) as Caption[];
  const captionFontSize = Math.max(
    40,
    (brand.typography as {caption_size_px?: number}).caption_size_px ?? 66,
  );

  return (
    <AbsoluteFill
      style={{
        fontFamily: `'${brand.typography.body_family}', ${brand.typography.fallback}`,
        backgroundColor: brand.palette.primary,
        letterSpacing: 0,
      }}
    >
      <TransitionSeries>
        {timeline.scenes.flatMap((scene, index) => {
          const durationInFrames = getSceneDurationFrames(scene, fps);
          const nodes: React.ReactNode[] = [
            <TransitionSeries.Sequence key={scene.id} durationInFrames={durationInFrames}>
              <Scene scene={scene} index={index} isFirst={index === 0} />
            </TransitionSeries.Sequence>,
          ];
          if (index < timeline.scenes.length - 1) {
            const nextScene = timeline.scenes[index + 1];
            const incoming = getTransitionDurationFrames(nextScene.transition_in, fps);
            const outgoing = getTransitionDurationFrames(scene.transition_out, fps);
            const rawFrames = incoming > 0 ? incoming : outgoing;
            const transType = incoming > 0 ? nextScene.transition_in.type : scene.transition_out.type;
            const maxAllowed = Math.min(durationInFrames, getSceneDurationFrames(nextScene, fps));
            const safeFrames = Math.min(rawFrames, Math.max(0, maxAllowed - 1));
            if (safeFrames > 0 && transType && transType !== 'cut' && transType !== 'none') {
              nodes.push(renderTransition(transType, safeFrames, `tr-${scene.id}-${nextScene.id}`));
            }
          }
          return nodes;
        })}
      </TransitionSeries>

      {captions.length > 0 ? (
        <TikTokCaptions
          captions={captions}
          fontFamily={`'${brand.typography.body_family}', ${brand.typography.fallback}`}
          fontSize={captionFontSize}
          activeColor={brand.palette.accent}
          textColor={brand.palette.text_on_primary}
          safeArea={safeArea}
        />
      ) : null}

      {timeline.audio.map((cue) => (
        <Sequence
          key={`${cue.role}-${cue.asset_id}-${cue.start_frame}`}
          from={cue.start_frame}
          durationInFrames={Math.max(1, cue.duration_frames)}
          premountFor={fps}
        >
          <MusicCue cue={cue} />
        </Sequence>
      ))}

      {timeline.voiceover.enabled
        ? timeline.voiceover.cues.map((cue) => (
            <Sequence
              key={`voice-${cue.asset_id}-${cue.start_frame}`}
              from={cue.start_frame}
              durationInFrames={Math.max(1, cue.duration_frames)}
              premountFor={fps}
            >
              <Audio src={assetUrl(cue.asset_id)} volume={cue.gain ?? 1} />
            </Sequence>
          ))
        : null}

      <SafeZoneGuide
        show={showSafeZone}
        topPx={safeArea.topPx}
        bottomPx={safeArea.bottomPx}
        sidePx={safeArea.sidePx}
      />
    </AbsoluteFill>
  );
};
