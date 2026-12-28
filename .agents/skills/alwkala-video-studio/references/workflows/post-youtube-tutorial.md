# Workflow: Post-Production YouTube, Tutorials & B-Roll Library

Covers prep for long-form and educational editing: **Educational YouTube Editor**, **Screen-Recording Tutorials**, and **B-Roll Library Indexing/Search**. Use Remotion for the final composition and export.

## Steps
1. **B-Roll Cataloging (if B-roll folder exists)**:
   - Run `python scripts/video_engine.py index <broll_folder> -o broll_index.json`.
   - Use `search broll_index.json "<Arabic or English query>"` to match clips to script beats.
2. **Transcribe & Structure (`canvas: [1920, 1080]`)**:
   - Run `transcribe` and clean `work/words.json`.
   - Group segments into logical chapters (`card` or `title` overlays).
   - For screen recordings: use `screen` layout with `zoom_rect: [x, y, w, h]` on key UI areas and `speed: 1.5`–`2.0` on repetitive typing/loading.
3. **Compose, SRT & Deliverables**:
   - Put the 16:9 composition and title/segment timing in Remotion `timeline.json` and render from the campaign workspace.
   - Run `srt` to export transcript/subtitle timing when needed, then map caption cues to the Remotion edit timeline.
   - Generate YouTube chapters (timestamps in output time) and video description in **Arabic**.

## Validation Checklist
- [ ] `zoom_rect` coordinates stay within source screen dimensions.
- [ ] Retimed `.srt` matches the edited output timeline.
- [ ] Remotion preview/contact sheet confirms clean chapter cards and legible UI zooms.
