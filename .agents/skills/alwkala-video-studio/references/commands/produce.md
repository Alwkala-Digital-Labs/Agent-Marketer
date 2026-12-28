# Command: produce

Generate tool-specific English AI prompts, audio/VO plan, and post-production editing notes.

## Dispatch Steps
1. Load `../memory/tool-intelligence.md`, `../memory/audio-editing.md`, and `../memory/templates.yaml`.
2. For each shot in the storyboard:
   - Write `keyframe_prompt_en` (if T2I -> I2V workflow) and `video_prompt_en` in **English** following the canonical prompt formula.
   - Specify `audio_vo_sfx` (Arabic VO script + SFX cues + music ducking).
   - Specify `edit_note` as implementation-ready Remotion direction: source trims, scene duration, title/caption copy, motion and safe-area placement, overlay IDs, transitions, speed ramps, and frame-timed music/VO/SFX cues.
3. Present the complete production sheet in **Arabic** with **English** prompts.

## Do Not
- Do not put typography/logo generation inside AI video prompts unless explicitly requested; reserve crisp text and logos for the Remotion composition.
