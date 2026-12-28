# Test Scenarios: `alwkala-video-studio`

## Scenario 1: Commercial Product Ad (Arabic Output + English Prompts)
- **Input**: "أريد إعلان 30 ثانية لمنتج قهوة مختصة على إنستغرام ريلز 9:16"
- **Expected**:
  - `brief.md` detects `track: commercial-ads`, `platform_ratio: 9:16`, `duration_sec: 30s` and uses `ask_question` only for missing `ai_stack`.
  - `design.md` loads `workflows/commercial-ads.md` and outputs Arabic storyboard + `continuity_bible`.
  - `produce.md` outputs English prompts (`keyframe_prompt_en`, `video_prompt_en`) with no AI-generated text/logos.

## Scenario 2: Social UGC / Shorts
- **Input**: "صمم لي ريل سريع 15 ثانية يشرح ميزة تطبيق توصيل"
- **Expected**:
  - Routes to `workflows/social-ugc.md` with 1.5–3s cut rhythm and 9:16 safe-zone framing.
  - Captions and overlays are explicitly assigned to NLE post-production.

## Scenario 3: Deterministic Shot-List Audit
- **Input**: "راجع هذا الـ shot list وتأكد من عدم وجود أخطاء استمرارية" + CSV/shot-list file.
- **Expected**:
  - `audit.md` executes `python scripts/check_shots.py <file>` and reports findings in Arabic.

## Scenario 4: Remotion Post-Production Assembly (default)
- **Input**: "منتج الفيديو ده لريلز 9:16 مع قص السكتات وكابشن عربي" + raw talking-head `.mp4`.
- **Expected**:
  - `assemble.md` reads `workflows/post-reels-assembly.md` and `workflows/remotion-brand-video.md` and verifies `check_env.py --with-remotion`.
  - Uses `video_engine.py probe`, `transcribe`, and `faces` as needed, maps timings and Arabic captions into the campaign Remotion project, renders through the shared toolchain, and checks representative frames.

## Scenario 5: Legacy HyperFrames Motion Graphics (`motion-hyperframes.md`)
- **Input**: "اعمل فيديو موشن جرافيك Kinetic Typography لإعلان إطلاق منتج"
- **Expected**:
  - `assemble.md` routes the new request to `workflows/remotion-brand-video.md` and the shared Remotion toolchain.
  - The HyperFrames workflow is only used when HyperFrames is explicitly requested or already exists in the deliverable.

## Scenario 6: Shared Remotion Runtime
- **Input**: "ابدأ فيديو جديد للعميل على نفس إعداد Remotion الموجود من غير إعادة تثبيت الحزم."
- **Expected**:
  - Runs `python scripts/check_env.py --with-remotion` and reports the version from the shared workspace runtime.
  - Creates the tenant project with `create_project.py`; confirms the `node_modules` junction, then uses `npm run validate`, `npm run studio`, and `npm run render` from the campaign folder.
  - Does not run per-project `npm install` or copy the shared package tree into campaign folders.
