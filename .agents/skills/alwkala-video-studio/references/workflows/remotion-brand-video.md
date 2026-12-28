# Workflow: Remotion Brand Video Assembly

Remotion is the default final compositor for new video projects in this workspace. It combines real or generated source clips, brand-approved graphics, animated titles, transitions, and music/VO/SFX in one frame-based composition.

## 1. Create or locate the campaign project

- Use the neutral starter at `templates/remotion-brand-video-boilerplate/` and shared packages at `toolchains/remotion/node_modules`.
- Create a tenant-isolated project under its campaign workspace. The starter creator validates the shared package versions and creates a junction; do not run dependency installation inside each campaign.
- For an existing Remotion project, first inspect its composition and source assets; reuse its project structure if already established instead of creating a duplicate.
- Preserve the selected generation path and upstream approval gates. Storyboard, brand asset gate, and pilot-shot approval happen before batch generation.

## 2. Set brand and asset data

- Start with `CREATIVE-BRIEF.md`, then complete `brand.json`: tenant ID/name, locale/dialect, palette and text contrast, typefaces/files, logo, product/packaging rules, visual guidance, safe areas, canvas, and frame rate.
- Add approved local media to `public/assets/`. Inventory footage, stills, product/packaging, cutout graphics, logos, fonts, music, SFX, and VO in `assets.json`, with source and license/permission notes. Use transparent files for composited graphics; inspect cutout edges against light and dark backgrounds.
- Check every referenced asset exists before composition work. Keep each tenant's assets local to its project.

## 3. Build the timeline

`timeline.json` is the single source of truth for edit decisions:

- Use scene frame counts that add up to the target runtime at `fps`.
- For footage, specify asset ID, source trim, fit/crop, color treatment, camera scale, and speed-ramp frame ranges/rates.
- For titles and overlays, specify exact copy, enter/exit frames, position, visual style, asset IDs, and duration. Keep RTL copy/dialect natural and within safe areas.
- Specify incoming/outgoing transition type and duration at each cut.
- Place music, VO, and SFX on separate timed cues. Duck the music when VO is active. Align transient SFX with a cut, reveal, or physical action. Keep bed gain and source assets adjustable.

## 4. Prepare source media when needed

Use `scripts/video_engine.py` for `probe`, `transcribe`, `silences`, `faces`, `matte`, and B-roll catalog/search when these analyses are useful. Use its timing/transcript output to inform `timeline.json`. Its legacy `plan.json` renderer is not the final Remotion plan. Avoid an FFmpeg pre-render unless an asset genuinely needs a format or matte conversion that Remotion cannot consume directly.

## 5. Validate, preview, and render

From the campaign project:

```powershell
npm run validate
npm run studio
npm run render
```

Use the shared `node_modules` junction. Do not run `npm install` in the campaign. Preview representative stills, every scene boundary, and the final CTA. Revise timing/layout when the actual render shows clipped titles, hidden product details, incorrect branding, bad crops, empty graphic plates, or missed sound cues.

Before delivery, verify output duration, dimensions, fps, audio/video tracks, and visible brand identity. Keep a contact sheet/preview and concise render notes next to the export.

## Exceptions

- Use FFmpeg/video-engine output only for a user-requested legacy plan or a concrete preprocessing/compatibility need.
- Use HyperFrames only when the user explicitly requests it or an existing deliverable is already authored there; don't initialize a separate HyperFrames install for a new campaign.
