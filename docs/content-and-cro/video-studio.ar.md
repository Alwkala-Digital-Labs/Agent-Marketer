# استوديو الفيديو والصوت وجسر <bdi dir="ltr">Remotion</bdi>

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

يضيف **Agent-Marketer `v0.18.0`** منظومة متكاملة لإنتاج الفيديو والصوت متعددة العلامات التجارية، مخصّصة لإعلانات Reels العربية والإنجليزية وفيديوهات الشرح والبرومو.

## المكونات الأساسية

| الطبقة | المسار | الدور |
| :--- | :--- | :--- |
| **مهارة الإخراج والإنتاج** | `.agents/skills/alwkala-video-studio/SKILL.md` | مسار `Brief ← Storyboard ← Production ← Assembly ← Audit` مع خطوط `Cairo` و`tmanya-display` المدمجة |
| **مهارة ريلز `Remotion`** | `.agents/skills/remotion-brand-video-studio/SKILL.md` | قواعد الحركة العربية BiDi، ومناطق الأمان لإعلانات Meta Reels (`270 / 672 / 65`)، وحد أدنى للخط `40px` |
| **ملف الـ Playbooks** | `config/video_playbooks.yaml` | المقاسات والخطوط ومناطق الأمان والأنماط القابلة لإعادة الاستخدام |
| **خدمة استوديو الفيديو** | `src/agent_marketer/modules/video_studio.py` | `check_remotion()` و`remotion_init_project()` و`remotion_configure_project()` و`remotion_validate_project()` و`build_remotion_captions()` و`remotion_render_stills()` و`remotion_render_project()` |
| **موجّهات مزودي `AV`** | `src/agent_marketer/modules/av_providers.py` | `GeminiVeoProvider` (مع حارس منع التراجع الصامت)، و`CustomHttpVideoProvider`، و`VoiceProviderRouter` (`edge_tts`, `gemini_tts`, `openai_tts`, `external_file`) |
| **خدمة الصوت** | `src/agent_marketer/modules/audio_studio.py` | `probe_audio_duration()` (دون الحاجة إلى `ffprobe`)، و`master_three_layer_audio()` للمزج ثلاثي الطبقات |
| **قالب `Remotion`** | `templates/remotion-brand-video-boilerplate/` | مكتبة `src/motion/` (`timing.ts`, `fonts.ts`, `Appear.tsx`, `WordReveal.tsx`, `FittedTitle.tsx`, `TikTokCaptions.tsx`, `SafeZoneGuide.tsx`) و`BrandVideo.tsx` و`scripts/validate_project.py` |
| **بيئة Node المشتركة** | `toolchains/remotion/` | ملفات `package.json` و`package-lock.json` مثبّتة ومشتركة بين جميع مشاريع الفيديو |

## ضوابط الإنتاج

- عرض **Storyboard** لقطة بلقطة وتخيير المستخدم بين مسارات الإنتاج (`local_footage`, `google_flow`, `gemini_veo`, `custom_http`).
- **منع التراجع الصامت:** عند تعذّر رفع أصل صورة مرجعية يتوقف التنفيذ ولا يتحول تلقائياً إلى توليد نصي فقط.
- **بوابة اللقطة التجريبية (1 Pilot Shot):** اعتماد لقطة تجريبية واحدة قبل التوليد الجماعي.
- **الرندر المحكوم بالموافقة:** تدعم `remotion_render_project()` وضع `dry_run` وبوابات الموافقة قبل حفظ `.mp4`.

## واجهات CLI وHTTP Sidecar وMCP

```powershell
# فحص البيئة وRemotion
agent-marketer video env --with-remotion
agent-marketer video remotion check

# فحص قائمة اللقطات وخطط المونتاج
agent-marketer video check-shots --csv path/to/shots.csv
agent-marketer video validate-plan --plan path/to/plan.json

# دورة حياة مشروع Remotion
agent-marketer video remotion init --target work/my_reel
agent-marketer video remotion validate --project work/my_reel
agent-marketer video remotion stills --project work/my_reel
agent-marketer video remotion render --project work/my_reel --dry-run

# توليد ومزج الصوت
agent-marketer audio synthesize --text "مرحباً بكم" --out data/vo.mp3
agent-marketer audio master --vo data/vo.mp3 --music data/bed.mp3 --out data/final.wav
```

- **HTTP Sidecar:** مسارات `/v1/video/remotion/*` مع دعم المهام غير المتزامنة.
- **أدوات MCP:** `video_remotion_*` عبر `agent-marketer serve --mode mcp`.
- **لوحة الويب:** `/ui/partials/video-studio` وتبويب الإعدادات `/ui/partials/system?tab=video`.
