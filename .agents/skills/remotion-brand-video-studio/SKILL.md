---
name: remotion-brand-video-studio
description: Build reusable, brand-specific Remotion videos from a brand profile, organized media assets, and a timed creative direction plan. Use for multi-tenant Reels, ads, shorts, product promos, and motion-graphics video production.
---

# Remotion Brand Video Studio

Use the starter at `templates/remotion-brand-video-boilerplate/` for repeatable Remotion projects. Keep the renderer generic; supply every tenant's identity, assets, copy, and editorial decisions through project data.

## Workflow

1. **Create the tenant project.** Use the starter's `scripts/create_project.py` to copy the brand-neutral source and project data into a client/campaign workspace. When an existing Remotion installation is available, pass it through `--toolchain-root`; the creator checks required package versions and creates a junction to its `node_modules` rather than reinstalling or copying dependencies. Keep client deliverables and source media in that tenant's project.
2. **Define brand parameters first.** Complete `brand.json`: colors and contrast pairings, fonts and supplied font files, logo variants, product/packaging references, tone and dialect, safe areas, and visual do/don't guidance. Treat product appearance as fixed when real packaging/product assets exist. Do not put a client identity in shared renderer code.
3. **Build the asset library.** Inventory the supplied footage, stills, logos, fonts, music, SFX, and voice tracks in `assets.json`; record source, license/permission note, duration, intended use, and any trim/crop/transparency work. Prefer approved brand assets and local production media. For generated assets follow the workspace's production choice and brand gates; never silently substitute generic packaging when branded product assets are required. Keep generated and source assets distinguishable. When extracting pieces from a composite image, check whether its background is real alpha or a checkerboard baked into RGB before removing it; inspect edges on light and dark previews. Keep collection/selection distinct from generation: reuse supplied licensed media when possible, and generate only on the production path the user selected.
4. **Write the creative plan.** Fill `timeline.json` with ordered scenes, durations, source time ranges, speed changes, crop/motion, on-screen copy, motion behavior, transitions, and synchronized music/VO/SFX cues. Fit the complete edit to the requested runtime and platform safe areas. Match transitions and sound to action and beat; duck music under speech when needed.
5. **Implement only missing reusable behavior.** Compose from the plan and brand data. Use frame-based deterministic animation (`useCurrentFrame`, `interpolate`, `Sequence`), explicit media trim/playback behavior, and data-driven assets. Avoid tenant-specific branches and hardcoded brand strings in components.
6. **Validate and render.** Run the project validator, resolve every referenced asset/font, verify timeline bounds and track timing, preview scene boundaries and representative frames, then render a review export. Confirm the final export's duration, dimensions, fps, and audio/video tracks before delivery. Keep a contact sheet and render notes with the project.

When an upstream request requires generating AI video or styleframes, use the existing `alwkala-video-studio` skill for the shot storyboard, production-path choice, brand asset gate, and pilot-shot approval. This Remotion skill covers organization and assembly of the chosen/generated assets.

## Production Decisions

- Make the actual footage or approved product visuals carry the story; motion graphics support them and should not obscure the product, logo, faces, or critical copy.
- Use the supplied brand font when available. If unavailable, record the chosen fallback in brand data and disclose it in project notes.
- Build sound from tracks in the project or user-authorized sources. Track licenses/attribution in the asset manifest. Keep source music and authored SFX identifiable and separately adjustable.
- Treat the timeline as the source of truth for timing, transitions, speed ramps, sound cues, and title entrances. Avoid editing timing in unrelated JSX constants.
- Preserve each tenant's workspace boundaries. Shared code and starter data remain client-neutral; copy or reference approved brand assets inside the tenant workspace.
- Keep one stable shared Remotion installation for dependencies; tenant projects hold only brand/project data and a junction to that runtime. Remotion Agent Skills are instruction files separate from npm packages; use the already available workspace/host skills rather than reinstalling them per tenant.

## Files

- Starter project and data contract: `templates/remotion-brand-video-boilerplate/README.md`
- Reels motion & Arabic typography rules: `.agents/skills/remotion-brand-video-studio/references/reels-motion-rules.md`
- Reusable motion library: `templates/remotion-brand-video-boilerplate/src/motion/`
- Brand, asset, and timeline examples: starter `brand.json`, `assets.json`, `timeline.json`
- Workspace creation and validation: starter `scripts/`
