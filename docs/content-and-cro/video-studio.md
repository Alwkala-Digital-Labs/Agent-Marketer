# AI Video Studio, Audio Studio & Remotion Bridge

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

**Agent-Marketer `v0.18.0`** introduces an end-to-end, multi-tenant video and audio production stack designed for Arabic and English paid social Reels, explainers, and brand promos.

## Components

| Layer | Path | Role |
| :--- | :--- | :--- |
| **Director & Pipeline Skill** | `.agents/skills/alwkala-video-studio/SKILL.md` | Brief → Storyboard → Production → Assembly → Audit with bundled `Cairo` & `tmanya-display` fonts |
| **Remotion Reels Skill** | `.agents/skills/remotion-brand-video-studio/SKILL.md` | Arabic BiDi motion rules, `9:16` Meta Paid Reels safe zones (`270 / 672 / 65`), `40px` minimum font floor |
| **Playbooks Config** | `config/video_playbooks.yaml` | Reusable aspect ratios, typography floors, safe zones, and style presets |
| **Video Studio Service** | `src/agent_marketer/modules/video_studio.py` | `check_remotion()`, `remotion_init_project()`, `remotion_configure_project()`, `remotion_validate_project()`, `build_remotion_captions()`, `remotion_render_stills()`, `remotion_render_project()` |
| **AV Provider Routers** | `src/agent_marketer/modules/av_providers.py` | `GeminiVeoProvider` (with no-silent-fallback image-to-video guard), `CustomHttpVideoProvider`, and `VoiceProviderRouter` (`edge_tts`, `gemini_tts`, `openai_tts`, `external_file`) |
| **Audio Mastering Service** | `src/agent_marketer/modules/audio_studio.py` | `probe_audio_duration()` (no `ffprobe` required) and 3-layer `master_three_layer_audio()` |
| **Remotion Boilerplate** | `templates/remotion-brand-video-boilerplate/` | `src/motion/` (`timing.ts`, `fonts.ts`, `Appear.tsx`, `WordReveal.tsx`, `FittedTitle.tsx`, `TikTokCaptions.tsx`, `SafeZoneGuide.tsx`), `BrandVideo.tsx`, `Root.tsx`, `scripts/validate_project.py` |
| **Shared Node Runtime** | `toolchains/remotion/` | Pinned `package.json` & `package-lock.json` shared across generated brand video projects |

## Production Guardrails

- Present a shot-by-shot **Storyboard** and let the operator choose the production path (`local_footage`, `google_flow` Asset-First, `gemini_veo`, or `custom_http`).
- **No silent fallback:** If an asset upload fails during image-to-video generation, execution halts instead of silently reverting to text-only output.
- **1 Pilot Shot Gate:** Approve one pilot render/still before batch rendering or paid API generation.
- **Approval-gated rendering:** `remotion_render_project()` enforces dry-run and approval gates before writing final `.mp4` outputs.

## CLI, HTTP Sidecar & MCP Surfaces

```powershell
# Environment & Remotion checks
agent-marketer video env --with-remotion
agent-marketer video remotion check

# Shot-list & plan validation
agent-marketer video check-shots --csv path/to/shots.csv
agent-marketer video validate-plan --plan path/to/plan.json

# Remotion project lifecycle
agent-marketer video remotion init --target work/my_reel
agent-marketer video remotion validate --project work/my_reel
agent-marketer video remotion stills --project work/my_reel
agent-marketer video remotion render --project work/my_reel --dry-run

# Audio synthesis & mastering
agent-marketer audio synthesize --text "Hello world" --out data/vo.mp3
agent-marketer audio master --vo data/vo.mp3 --music data/bed.mp3 --out data/final.wav
```

- **HTTP Sidecar:** `/v1/video/remotion/*` (including async job execution).
- **MCP Tools:** `video_remotion_*` exposed by `agent-marketer serve --mode mcp`.
- **Web UI:** `/ui/partials/video-studio` and Settings Hub tab `/ui/partials/system?tab=video`.
