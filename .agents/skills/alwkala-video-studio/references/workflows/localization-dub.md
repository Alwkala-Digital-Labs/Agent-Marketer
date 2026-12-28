# Workflow: Video Localization & Dubbing

Translate and dub an existing video into Arabic or English while preserving timing, tone, and synced captions.

## Steps
1. **Probe & Transcribe**: Run `python scripts/video_engine.py probe <video>` and `transcribe <video> -o work/words.json`.
2. **Rhythmic Translation**: Translate/adapt script segments to match each segment's exact duration window (Arabic: ~2.2–2.5 words/sec; English: ~2.5–2.8 words/sec).
3. **Dubbing / VO Generation**: Generate or record target-language VO (via `Voice-Over-Engine` 24kHz WAV or `edge-tts`), keeping natural pauses.
4. **Mix & Time Captions in Remotion**: Record the VO file and cue frames in `assets.json`/`timeline.json`; lower or mute original source audio, duck the music under dialogue, and align captions to the dubbed track. Use the approved brand font from `brand.json`.

## Validation Checklist
- [ ] Translated VO fits within each segment's duration without rushed 1.5x+ speedups.
- [ ] Subtitles/captions are retimed to the dubbed audio.
- [ ] Final output is checked for platform-appropriate loudness and clear VO/music balance.
