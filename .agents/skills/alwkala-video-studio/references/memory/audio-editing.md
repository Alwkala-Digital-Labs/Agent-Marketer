# Audio & Post-Production Rules

<!-- last-verified: 2026-12-17 -->

Operational rules for voiceover, SFX, music, and NLE editing.

## 1. Audio Architecture (3-Layer Mix)
1. **Voiceover (VO) / Dialogue**: Crisp, paced with 0.5s breathing room at shot boundaries.
   - **Rhythmic Duration Budgets (Arabic)**:
     - **15s Reel/Short**: 32–38 words (Hook 6–8w, Body 18–22w, CTA 6–8w).
     - **30s Ad/Reel**: 65–75 words (Hook 10–12w, Body 45–50w, CTA 10–13w).
     - **60s Explainer**: 130–150 words.
   - **MENA Dialects & Dialogue**: Support 27 Arabic dialects (Egyptian, Saudi/Gulf, Levantine, Maghrebi, MSA) and dual-speaker dialogues.
2. **SFX (Sound Effects)**: Diegetic sounds (whooshes, clicks, footsteps, pour, ambience) timed to visual transients.
3. **Music Bed**: Tempo (BPM) matched to cut rhythm. Duck music by -12dB to -18dB under VO.

## 2. Broadcast Mastering & `Voice-Over-Engine` Handoff
- **ITU-R BS.1770 LUFS Targets**: choose a platform-appropriate target (commonly `-14 LUFS` Social/YouTube, `-16 LUFS` Mobile/Podcasts, or `-23 LUFS` Broadcast). The Remotion composition controls track gain and ducking; when measured loudness normalization is required, apply it as an explicit post-render audio mastering step and verify the resulting file.
- **Signal Hygiene**: Apply 80Hz High-Pass Filter (HPF) on raw VO to remove rumble.
- **Voice-Over-Engine Handoff**: Generate/master dialect VO in `Voice-Over-Engine` → export WAV + `.srt` → register audio and caption timing in the Remotion campaign timeline.

## 3. Editing & Pacing
- **Hook (0–3s)**: Fastest visual change or strongest audio/visual contrast.
- **Cut-on-action**: Cut mid-movement to hide AI clip boundaries.
- **Overlays**: Add Arabic/English typography, lower-thirds, brand logos, and captions in Remotion—never rely on raw AI generation for crisp text.
