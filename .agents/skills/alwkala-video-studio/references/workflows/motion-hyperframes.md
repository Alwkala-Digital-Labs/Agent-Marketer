# Legacy Workflow: HyperFrames Motion Graphics (HTML/CSS/GSAP)

Use this workflow only when the user explicitly requests HyperFrames or an existing deliverable is authored in HyperFrames. New kinetic typography, product promos, UI/website-to-video, and motion-graphics work defaults to Remotion (`remotion-brand-video.md`).

## Runtime Rules
- Always invoke via **`npx --yes hyperframes`** (never `npx @hyperframes/cli`, which returns 404).
- Requires `Node.js >= 22` and `ffmpeg` (verified via `python scripts/check_env.py --with-hyperframes`).
- Embed bundled `assets/fonts/tmanya-display.otf` and `assets/fonts/Cairo-*.ttf` via `@font-face` with `dir="rtl"` for crisp Arabic motion typography.

## Steps
1. **Pre-flight**: Run `python scripts/check_env.py --with-hyperframes` and `npx --yes hyperframes doctor` (if first run).
2. **Scaffold**: Run `npx --yes hyperframes init <project_dir>` (or select template: `kinetic-type`, `product-promo`, `swiss-grid`).
3. **Author & Style**: Apply user `brand.yaml`/`brand.json` colors + `Tmanya Display` / `Cairo` fonts in HTML/CSS + GSAP timelines (`data-*` timing attributes).
4. **Lint & Render**: Run `npx --yes hyperframes lint` and `npx --yes hyperframes render -o out.mp4`.
5. **Post-Mix (Optional)**: If mixing with Arabic VO or `--lufs -14` normalization, pass rendered clip through `video_engine.py`.

## Validation Checklist
- [ ] `npx --yes hyperframes lint` passes with zero errors.
- [ ] Arabic text uses `dir="rtl"` and bundled `Tmanya Display` / `Cairo` fonts.
- [ ] Output resolution matches target (`1080x1920` Reels or `1920x1080` Web/YouTube).
