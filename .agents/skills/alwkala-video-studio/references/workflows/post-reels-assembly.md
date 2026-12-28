# Workflow: Post-Production Reels & Shorts Assembly

Covers preparation of short-form edits: **Business Reels**, **Personal Reels**, **Depth-UI Reels**, **Ranking / Tier-List Reels**, and **YouTube-to-Shorts Clips**. The final new-project composition is built and rendered in Remotion (`remotion-brand-video.md`).

## Steps
1. **Probe & Transcribe**: Run `probe` and `transcribe` on the source video; proofread `work/words.json` for Arabic spelling.
2. **Spatial & Matte Prep**:
   - Run `faces` for 9:16 speaker centering.
   - If using `depth` layout (UI/channel behind speaker), run `matte` to generate `work/mask.mp4`.
3. **Prepare the scene map for Remotion (`canvas: [1080, 1920]`)**:
   - **Hook (0–3s)**: `full` or `card` with a 2–5 word `title`.
   - **Body**: Mix `full` (alternating `zoom: 1.0` / `[1.0, 1.12]`), `split` (product/chart on top), `broll`, or `depth` (`background_zoom: [1.0, 1.06]`).
   - **Silence Removal**: Leave gaps between segment `end` and next `start` using `words.json` boundaries (±0.08s).
   - **Captions**: Enable word-by-word Arabic captions (`font: "Cairo"`, `words_per_line: 3`, `position: 0.78`).
4. Transfer approved trims, focus/crop, captions, beats, overlays, and speed changes into the campaign `timeline.json`. Render and inspect through Remotion. Generate a contact sheet to verify framing, mask/overlay edges, and caption readability.

## Validation Checklist
- [ ] All segments >= 0.6s and cut on word boundaries.
- [ ] Campaign `brand.json` uses the approved brand font and colors.
- [ ] Contact sheet (`check.jpg`) shows no clipped heads, overlapping titles, or unreadable captions.
