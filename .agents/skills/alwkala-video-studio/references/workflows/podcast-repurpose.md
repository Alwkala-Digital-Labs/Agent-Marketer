# Workflow: Podcast & Long-Form Repurposing

Prepare high-retention 9:16 vertical clips from interviews, podcasts, or webinars. Use `video_engine.py` to probe and mine timing; assemble each approved clip in Remotion.

## Steps
1. **Probe & Transcribe**: Run `transcribe <video> -o work/words.json --model large-v3` (for accurate Arabic) and `faces <video> -o work/faces.json`.
2. **Clip Mining**: Identify 3–5 self-contained moments (20–45s each) with a strong opening hook, clear insight/conflict, and clean ending.
3. **Build Remotion scenes (`canvas: [1080, 1920]`)**:
   - Use `full` layout with `"focus": "auto"` (face-centered crop) and alternating `zoom` (`1.0` ↔ `1.10`) on retakes/silence cuts.
   - Add a 2–5 word Arabic hook `title` on the opening segment (`Tmanya Display` / `Cairo`).
   - Enable word-by-word captions (`words_per_line: 3`, `position: 0.78`).
4. **Render & Inspect**: Render each clip from the tenant Remotion project. Inspect a contact sheet and check captions, framing, dialogue/music balance, and duration.

## Validation Checklist
- [ ] Each clip opens with a standalone hook (no "as I said earlier..." context dependency).
- [ ] `faces.json` keeps the active speaker centered in 9:16 with no clipped heads.
- [ ] Silences/fillers are cut cleanly on word boundaries (`>= 0.6s` segments).
