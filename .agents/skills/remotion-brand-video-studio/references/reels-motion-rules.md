---
name: remotion-reels-motion
description: Rules for animating graphics and Arabic/Latin typography in Remotion for 9:16 Reels/Shorts/TikTok videos. Load when authoring or reviewing any scene, caption, or transition.
globs: ["src/**/*.{ts,tsx}"]
---

# Remotion Reels Motion Rules (`remotion-reels-motion`)

Requires **Remotion `4.0.490+`** (workspace shared runtime is **`4.0.506`**, with all required packages already installed in `toolchains/remotion/node_modules`).

## 0. Setup
- Canvas: `1080×1920`, `30fps` (`60fps` only for ultra-fast motion).
- Express timings in seconds multiplied by `fps` from `useVideoConfig()` via `sec(s, fps)` from `src/motion/`.

## 1. Mandatory Rules
1. Drive every animation from `useCurrentFrame()` with `interpolate()` or `spring()`.
2. **Forbidden:** CSS `transition`, `animation`, `@keyframes`, and Tailwind `animate-*` classes.
3. **Forbidden:** `Math.random()`, `Date.now()`, `setTimeout()`. Use `random('seed')` for deterministic randomness.
4. Always pass `{extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}` (`CLAMP`) to every `interpolate()`.
5. Use discrete `scale`, `translate`, and `rotate` instead of `transform`. Always pass `output: 'perceptual-scale'` when interpolating `scale` (including inside `WordReveal` and Ken Burns zoom!).
6. Do not animate `width`, `height`, `top`, or `fontSize` (causes jitter and text reflow).
7. Put `interpolate()` inline inside `style` on elements intended for Remotion Studio visual editing.
8. Add `premountFor={fps}` on every `<Sequence>` that loads media (`<Video>`, `<Audio>`, `<Img>`).
9. Keep media in `public/` and reference with `staticFile()`. Use `<Img>` (never `<img>`).

## 2. Reusable Motion Library (`src/motion/`)
- `timing.ts` — `CLAMP`, `EASE_ENTER`, `EASE_EXIT`, `SPRING_POP`, `SPRING_SMOOTH`, `sec()`, `computeTotalDurationFrames()`
- `fonts.ts` — `loadBrandFonts()` / `useBrandFonts()` with `@remotion/fonts` + `delayRender()` / `continueRender()` (offline-safe; or `@remotion/google-fonts` when network is enabled)
- `Appear.tsx` — `Interactive.Div` enter/exit wrapper with `perceptual-scale`
- `WordReveal.tsx` — Arabic/Latin BiDi word-unit reveal (`toBiDiUnits` keeps consecutive Latin words intact, `letterSpacing: 0`, `lineHeight: 1.5`, `perceptual-scale`, `CLAMP`)
- `FittedTitle.tsx` — `fitText()` with `validateFontIsLoaded: true` after font load
- `TikTokCaptions.tsx` — `createTikTokStyleCaptions()` color-only active word highlight inside safe zone
- `SafeZoneGuide.tsx` — dev-only safe-zone border toggled with `--props '{"showSafeZone":true}'`

## 3. Arabic Typography & Safe Zones (`9:16`)
- Animate **by word or line**, never by individual character.
- Set `dir="rtl"`, `letterSpacing: 0`, `lineHeight: 1.4–1.6`, and `dir="auto"` per BiDi unit.
- Minimum font size on `1080px` width: **`40px`** (`Hook: 90–130px`, `Title: 72–90px`, `Caption: 60–76px`).
- **Meta Paid Reels Safe Area:** `top: 270px`, `bottom: 672px`, `left/right: 65px`.
- Hook must be readable from **Frame `0`** (no blank opening frames).

## 4. Transitions & Audio
- Use `<TransitionSeries>` + `linearTiming` (`slide`, `fade`, `wipe`), subtracting overlaps in `Root.tsx` via `computeTotalDurationFrames()`.
- Never leave a static image > 2s without subtle Ken Burns (`1.0 → 1.08` with `perceptual-scale`).
- Smooth music ducking under VO via `interpolate()` over `0.2s` ramp (no abrupt gain jumps).

## 5. Pre-Render QA Gate
- Run `npm run validate` (executes `scripts/validate_project.py` including static motion/Arabic/safe-zone lint).
- Run `npm run typecheck` (`tsc --noEmit`).
- Render diagnostic stills (`agent-marketer video remotion stills <project_dir> --frames 0,15,45 --show-safe-zone`) before full `.mp4` render.
