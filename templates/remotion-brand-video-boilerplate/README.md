# Remotion Brand Video Boilerplate

A brand-agnostic Remotion starter for short-form ads and social video. Brand identity, source media, titles, scene timing, transitions, and audio cues live in project data, not tenant-specific renderer code. Client workspaces default to `data/reports/video-projects/<client>/<campaign>/`.

## Start

1. Create a client/campaign workspace and point it to the already installed Remotion project, which becomes the shared package runtime:

   ```powershell
   python templates/remotion-brand-video-boilerplate/scripts/create_project.py --client client-slug --campaign campaign-slug
   ```

2. Add supplied media under the new project's `public/assets/` folders and update `assets.json` with source/license notes.
3. Fill `brand.json`, then plan every scene and audio cue in `timeline.json`.
4. Run the validator after all referenced assets are in place. The unconfigured template intentionally reports missing placeholder assets. Launch the studio or render from the tenant workspace; its `node_modules` junction reuses the existing installation:

   ```powershell
   npm run studio
   npm run validate
   npm run render
   ```

## Project data

- `brand.json` holds tenant identity and design parameters (palette, fonts, logo, product rules, tone, safe areas).
- `assets.json` maps stable asset IDs to relative public paths and provenance.
- `timeline.json` orders scenes and declares video trims/speed ramps, animated titles and overlays, transitions, and timed audio cues.
- `src/BrandVideo.tsx` renders the data model and should remain brand-neutral.
- `CREATIVE-BRIEF.md` captures the art direction, asset decisions, story beats, and sound plan before timeline implementation.

Replace only the sample data and files in a tenant copy. Keep the boilerplate unchanged so future clients can reuse the same engine.

## Shared tools and Remotion skills

The existing shared package installation lives at `<workspace>/toolchains/remotion/node_modules`. Each project keeps its own `brand.json`, timeline, source assets, and render output. The creator links only its `node_modules` folder to that shared installation and checks package versions first. Set `REMOTION_RUNTIME_ROOT` or pass `--toolchain-root` to use a different stable location. Update the central installation once; all tenant projects using its junction see that update. Legacy projects can use a compatibility junction to this shared runtime.

Remotion Agent Skills are separate from npm dependencies. The Remotion skill is already available to Codex in this workspace, and the `remotion-brand-video-studio` skill documents this workflow. Do not add skills to every tenant project just to reuse the Remotion packages.
