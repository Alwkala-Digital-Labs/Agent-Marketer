# هيكلية المستودع

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

يضم المستودع المكونات الأساسية التالية:

- `docs/` و`mkdocs.yml`: بوابة التوثيق ثنائية اللغة (EN/AR).
- `config/`: ملفات الإعدادات القابلة لإعادة الاستخدام (`vertical_preset.yaml`, `meta_inbox_automation_pack.yaml`, `video_playbooks.yaml`).
- `src/agent_marketer/`: حزمة وقت التشغيل (`ai/`, `core/`, `integrations/`, `modules/`, `adapters/`).
- `templates/remotion-brand-video-boilerplate/` و`toolchains/remotion/`: قالب وبيئة `Remotion` المشتركة لإنتاج فيديوهات الريلز.
- `.agents/`: إضافة `plugins/marketer/` و13 مهارة متخصصة في الإعلانات، والنشر العضوي، وSEO، والبحث، والتنقيب، والفيديو.
- `tools/`: أدوات التنفيذ والفحص (`google_ads/`, `oauth_bridge/`, `doc-craft/`, `scout/`, `seo_landing_audit.py`, `safety_gate.py`).
- `web/`: لوحة التحكم الموحّدة (`app.py`, `htmx_routes.py`, و13 وحدة داخل `web/htmx/`).
- `tests/`: 15 ملف اختبار `pytest` آلي.
- `data/examples/`: بيانات هيكلية وهمية (بيانات العملاء متجاهَلة في Git).
