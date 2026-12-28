# Legacy Video Engine CLI & `plan.json` Schema

<!-- last-verified: 2026-12-17 -->

Preparation utilities and legacy FFmpeg assembly powered by `scripts/video_engine.py` + `ffmpeg`. New final compositions use Remotion; see `../workflows/remotion-brand-video.md`. Remotion project data lives in `brand.json`, `assets.json`, and `timeline.json`. Do not translate a new Remotion edit back into this older `plan.json` schema.

## 1. CLI Commands (`python scripts/video_engine.py <cmd>`)
- `probe <media>` — inspect resolution, fps, duration, audio streams.
- `transcribe <media> -o work/words.json [--model large-v3] [--prompt "names"]` — word-level timestamps (Arabic supported).
- `silences <media> -o work/keep.json` — detect speech segments.
- `faces <video> -o work/faces.json` — track speaker head position for 9:16 auto-crop (`mediapipe`).
- `matte <video> -o work/mask.mp4 [--smooth 0.75]` — generate person foreground mask for `depth` layout.
- `render <plan.json> -o <out.mp4> [--lufs -14]` — cut, zoom, composite, caption, normalize loudness, and mix final video.
- `srt <words.json> -o <out.srt>` — export subtitles (supports retiming through `plan.json`).
- `sheet <video> -o work/check.jpg` — render thumbnail contact sheet for visual verification.
- `index <folder> -o broll_index.json` / `search <broll_index.json> "query"` — catalog & search B-roll (Arabic/English).

## 2. `plan.json` Top-Level Keys
- `source`: path to primary talking-head or screen recording.
- `brand`: path to `brand.json` (`theme`, `font: "Cairo"` or `"Tmanya Display"`, `fonts_dir`, `text`, `highlight`, `accent`, `accent_text`, `outline`, `background`).
- `loudnorm_lufs`: optional target LUFS (`-14` Social/YT, `-16` Mobile, `-23` Broadcast).
- `words`, `faces`, `matte`: paths to JSON/mask outputs from `video_engine.py`.
- `canvas`: `[1080, 1920]` (Reels/Shorts), `[1920, 1080]` (YouTube), `[1080, 1350]` (Feed).
- `fps`: `30` (default).
- `segments`: ordered list of source time-ranges (`start`, `end` in source seconds). Gaps between segments cut silences/retakes.
- `captions`: `{ "enabled": true, "style": "word|line", "words_per_line": 3, "position": 0.78 }`.
- `music`: `{ "file": "music.mp3", "gain_db": -20 }`.

## 3. Segment Layouts
| `layout` | Purpose | Key Options |
|---|---|---|
| `full` | Speaker fills frame (face-centered) | `zoom` (`1.15` or `[1.0, 1.12]`), `focus` (`"auto"` or `[x, y]`) |
| `broll` | Full-screen B-roll over speaker VO | `broll`, `broll_start`, `broll_zoom` `[from, to]` |
| `split` | Top media + bottom speaker | `top`, `top_start`, `top_zoom`, `top_fit`, `ratio` (0.5), `speaker_on_top` |
| `screen` | Screen recording on blurred self-bg | `zoom_rect` `[x, y, w, h]`, `speed` (`1.5`, `2.0`) |
| `depth` | UI/image behind cut-out speaker | `background`, `background_start`, `background_zoom` `[1.0, 1.06]` |
| `card` | Title over blurred speaker or solid bg | `title`, `color`, `blur_speaker: false` |

## 4. Clean Edit Rules
- Cut on word boundaries (`words.json` `start`/`end` ± `0.08s` air).
- Minimum segment duration: `0.6s`.
- Alternate `zoom` (`1.0` ↔ `1.12`) between consecutive `full` segments to make jump cuts intentional.
