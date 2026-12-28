# Command: assemble

Assemble and render final video in Remotion. Use local media tools for analysis and preparation when needed. Follow `../workflows/remotion-brand-video.md` for the project and timeline schema.

## Dispatch Steps
1. Read the matching post workflow (`post-reels-assembly.md`, `post-youtube-tutorial.md`, `podcast-repurpose.md`, or `localization-dub.md`) for editorial preparation, and read `remotion-brand-video.md` for final assembly.
2. Run `python scripts/check_env.py --with-remotion` to verify the shared runtime before project creation. Discover existing `brand.json`, `assets.json`, `timeline.json`, and user media before asking questions. Preserve earlier approved storyboard and production path. Use `scripts/video_engine.py probe` and, where needed, `transcribe`, `silences`, `faces`, `matte`, or B-roll index/search as preparation tools; do not use its legacy `plan.json` as the Remotion composition plan.
3. Create a campaign project with the starter creator and shared toolchain (normally no package install):

   ```powershell
   python templates/remotion-brand-video-boilerplate/scripts/create_project.py --client <client-slug> --campaign <campaign-slug> --output <campaign-root>
   ```

   The creator links the project to `toolchains/remotion/node_modules`, checks the pinned package versions, and leaves brand data and assets in the new project. If the shared runtime is stored elsewhere, pass `--toolchain-root <path>` or set `REMOTION_RUNTIME_ROOT`.

4. Define brand tokens and visual constraints in `brand.json`, inventory audio/VO/music/SFX/fonts/images/video/graphics and permissions in `assets.json`, then encode scene timing, trims, ramps, text motion, overlays, transitions, and timed audio in `timeline.json`. `CREATIVE-BRIEF.md` captures art direction first.
5. In the campaign folder, run `npm run validate`, inspect the composition with `npm run studio`, then `npm run render`. These commands use the shared linked toolchain; do not run `npm install` in the campaign. For explicitly retained legacy HyperFrames source, load `../workflows/motion-hyperframes.md`.
6. Inspect representative frames and scene boundaries; verify logo/product authenticity, copy fit, safe areas, transitions, sound sync, video duration, dimensions, fps, and audio tracks. Render a corrected version if checks fail. Deliver path, duration, dimensions, size, and summary in Arabic.

## Do Not
- Do not overwrite original user footage; stage intermediate files within the campaign workspace.
- Do not install dependencies per campaign or allow project files to resolve an unverified Remotion version.
- Preserve the runtime user requested. For spoken edits, keep cuts on word boundaries and long enough to retain intelligibility.
