# AI Video Tool Intelligence

<!-- last-verified: 2026-12-17 -->

Capabilities, prompt syntax, and constraints for AI video generation tools. All generation prompts MUST be written in **English**.

## 1. Three-Tier Execution Matrix (Cost & Local-First Routing)
- **Tier 0 — Local / Zero API Video Cost**: Local footage + shared Remotion runtime for the final edit; `scripts/video_engine.py` + `ffmpeg` for optional media probe/transcription/silence/face/matte work and B-roll index/search. Local or authorized TTS may supply VO. Best for Reels, tutorials, talking-head, and YouTube assembly.
- **Tier 1 — Hybrid (Keyframe T2I → I2V)**: Generate locked keyframes (`Midjourney` / `Flux` / `Nano Banana`) → animate with `Kling` / `Runway` / `Veo` → assemble, title, and caption in Remotion.
- **Tier 2 — Full AI + Programmatic Motion**: Direct T2V (`Veo 3` / `Sora 2` / `Kling 2.0`) + the shared Remotion runtime for brand graphics, kinetic typography, timing, transitions, and final audio mix. HyperFrames is legacy/explicit only.

## 2. Tool Selection & Per-Model Prompting Rules
- **Kling (1.6 / 2.0)**: Strong physics, human motion, and I2V fidelity (5s / 10s). In I2V, describe *only* subject motion + camera move; avoid re-describing static keyframe traits.
- **Runway Gen-3 / Gen-4**: Strong camera control & Motion Brush. Lead with camera verb (`Slow dolly in...`, `Camera orbits...`).
- **Google Veo (Veo 2 / Veo 3)**: High temporal consistency & native audio/SFX (Veo 3). Include explicit audio/ambience cues (`SFX: crisp espresso pour, soft cafe murmur`) when using Veo 3.
- **Sora 2**: Excels at continuous multi-beat temporal progression; structure prompts chronologically (`First..., then..., ending with...`).
- **Seedance 2.0 / 2.5**: Strong stylized/character motion; keep action single-threaded and specify lighting contrast clearly.
- **LTX-2**: Fast iteration & long-take coherence; use concise present-tense action sentences without contradictory camera tags.
- **Gemini Omni**: Multimodal video editing/extensions & first-to-last frame transitions; pair clean start/end keyframes with explicit transition motion.
- **Midjourney / Flux / Nano Banana**: Keyframe generation (T2I) before I2V to lock character, product, and composition.

## 2. Canonical Prompt Formula (English)
`[Shot Size & Lens] + [Subject & Action/Motion] + [Environment & Lighting] + [Camera Movement] + [Style/Mood & Technical Tags]`

### Prompt Rules
- Keep each prompt focused on **1 primary subject** and **1 clear camera move**.
- Use concrete visual verbs (*glides, pours, turns slowly, illuminates*) instead of abstract adjectives (*amazing, cinematic masterpiece*).
- Specify **negative constraints** when needed (e.g., *no text, no watermark, no morphing, no extra limbs*).
- For **I2V (Image-to-Video)**: Describe *only* the motion and camera movement—do not re-describe static details already locked in the keyframe image.

## 4. Google Flow & Remote Execution Patterns
- **Ingredients-to-Video**: Pass locked `character_sheet` (`portrait_ref`), product image, and location plate as ingredients alongside motion prompts.
- **Frames-to-Video & Clip Extension**: Generate start/end keyframes (`Nano Banana` / `Imagen`) for controlled transitions, then extend clips rather than regenerating from scratch.
- **Execution Backends (Rule 12)**:
  - *Official*: Gemini API (`gemini-api-dev` / `gemini-omni-flash-api` SDKs).
  - *Optional External MCP/REST*: User-connected `google-flow-mcp` (`uvx`) or `useapi/google-flow-api` bridges for `flow.google.com`.
