---
name: alwkala-video-studio
description: "End-to-end AI video design and production studio from creative brief to storyboard, tool-specific prompts, audio, and post-production. Use when planning, designing, scripting, storyboarding, or producing AI videos (ads, Reels, Shorts, cinematic stories, explainers, 3D motion, or editorial films), or auditing shot lists."
---

# Alwkala Video Studio

A command dispatcher for AI video design and production. Internal instructions are in English; user-facing outputs default to **Arabic**, with **English** prompts for AI video generation tools.

## Commands

| User intent | Command | What it loads |
|---|---|---|
| **New video project, brief, or `/brief`** | `references/commands/brief.md` | `memory/templates.yaml` + `manifest.json` (`decision_gates`) |
| **Creative direction, storyboard, continuity** | `references/commands/design.md` | `memory/production-rules.md` + `memory/templates.yaml` + matching `workflows/*.md` |
| **Shot list, AI prompts, audio, editing plan** | `references/commands/produce.md` | `memory/tool-intelligence.md` + `memory/audio-editing.md` + `memory/templates.yaml` |
| **Assemble, cut, motion-design, & render raw/AI clips** | `references/commands/assemble.md` | Shared Remotion runtime + `templates/remotion-brand-video-boilerplate/` |
| **Audit shot list, prompts, or continuity** | `references/commands/audit.md` | `scripts/check_shots.py` + `memory/production-rules.md` |

Read only the command file that matches the request.

## Production Tracks (Workflows)

1. `references/workflows/commercial-ads.md` — Commercial & product ads
2. `references/workflows/cinematic-story.md` — Cinematic storytelling
3. `references/workflows/educational-explainer.md` — Educational & explainer videos
4. `references/workflows/social-ugc.md` — Social, Reels, Shorts & UGC
5. `references/workflows/motion-3d.md` — 3D & motion graphics
6. `references/workflows/creative-editorial.md` — Creative editorial & brand films
7. `references/workflows/post-reels-assembly.md` — Reels/Shorts prep, beat timing, captions/transcripts, then Remotion final assembly
8. `references/workflows/post-youtube-tutorial.md` — YouTube/tutor prep and B-roll indexing, then Remotion final assembly
9. `references/workflows/remotion-brand-video.md` — Default final assembly, motion graphics, brand system, and rendering in Remotion
10. `references/workflows/motion-hyperframes.md` — Legacy/explicit HyperFrames projects only
11. `references/workflows/reference-analysis.md` — 5-aspect reference video deconstruction
12. `references/workflows/localization-dub.md` — Video translation, dubbing & retimed captions in Remotion
13. `references/workflows/podcast-repurpose.md` — Long-form podcast/interview to 9:16 clips in Remotion

## Tooling Scope (Rule 10)

- **Languages**: Python 3 (brief/shot validation, media preparation and runtime diagnostics), Node.js >= 22 with the workspace's shared Remotion runtime
- **Default renderer**: Remotion through `templates/remotion-brand-video-boilerplate/` and `toolchains/remotion/node_modules`; tenant projects use a checked junction and do not install dependencies per campaign.
- **Preparation tools**: `scripts/video_engine.py` and FFmpeg for probe, transcript/silence/face/matte analysis, and utilities when a workflow needs them. HyperFrames is a legacy/explicit alternate.
- **Mutations**: Local briefs, storyboards, manifests, project data, intermediate media, and rendered `.mp4` files
- **Network**: None required

## Skill vs MCP Boundary (Rule 12)

- **Skill Layer**: Creative direction, `character_sheet`, prompt formulas, CHAI QA, local media analysis, and Remotion assembly/rendering.
- **External MCP / API Layer**: Remote video/image generation (`Veo`, `Omni`, `Nano Banana`) is delegated to connected APIs or external MCP servers (e.g. `google-flow-mcp`) when available.

## Remotion Workspace Rules

- Use the shared runtime at workspace `toolchains/remotion/` and neutral starter `templates/remotion-brand-video-boilerplate/`. Keep every tenant's brand, assets, and timeline in that tenant's isolated campaign directory.
- Do not run `npm install`, `npx create-video`, or install Remotion packages for each campaign. The starter creator links the already installed runtime and checks package versions.
- Treat `brand.json`, `assets.json`, `timeline.json`, and `CREATIVE-BRIEF.md` as the brand and editorial inputs. Keep renderer code generic and avoid hardcoded client identity or product copy.
- Keep the existing storyboard, production-path, branded-product, and pilot-shot gates for generated media. Remotion assembles selected assets; it does not bypass the generation gates.
- For timed rendering workflows, read `references/workflows/remotion-brand-video.md`. The legacy `memory/plan-schema.md` is only for existing FFmpeg plans and is not the Remotion timeline schema.
