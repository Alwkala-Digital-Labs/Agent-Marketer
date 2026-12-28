**English** | [العربية](README.ar.md)

# Alwkala Video Studio

End-to-end AI video design and production skill. New final video assembly uses the workspace-shared Remotion system.

## Capabilities
- **Creative Direction & Storyboarding**: `brief`, `design`, `produce`, and `audit` commands with 6 generative tracks + 3 assembly/motion tracks.
- **Remotion Final Assembly (default)**: Brand-driven scenes, real footage, animated Arabic typography, graphics, transitions, speed ramps, VO/music/SFX timing, and renders through the shared runtime at `toolchains/remotion/`.
- **Media Preparation (`scripts/video_engine.py`)**: Probe, transcription, silence/face/matte analysis, SRT and B-roll indexing/search when useful. FFmpeg plans are legacy output, not the new Remotion timeline.
- **Multi-Tenant Brand Project**: `templates/remotion-brand-video-boilerplate/` keeps tenant identity in `brand.json`, provenance in `assets.json`, and edit timing in `timeline.json`; projects link to shared dependencies rather than installing them separately.
- **Environment Check**: `python scripts/check_env.py --with-remotion` validates the shared runtime. HyperFrames remains an explicit legacy path.
