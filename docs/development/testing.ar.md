# الاختبارات وفحوصات الجودة وCI/CD

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

## حزم الاختبارات الآلية (`pytest -q tests/` — 15 ملفاً)

| الملف | نطاق التغطية |
| :--- | :--- |
| `tests/test_core.py` | `web/app.py`، دمج CSV، تصدير CRM، قوالب Google Ads، وتدقيق SEO |
| `tests/test_safety_gate.py` | حجب الأوامر التدميرية والأسرار المضمّنة وحماية SSRF |
| `tests/test_runtime.py` | `MarketingRuntime`، `SkillsRegistry`، `AuditLogger`، `safe_sync_workspace`، HTTP/MCP، `doctor`/`onboard` |
| `tests/test_ai_engine.py` | `AIEngine`، التبديل التلقائي `ProviderRouter`، `ai_request_log`، و`AgentLoop` |
| `tests/test_settings_service.py` | `SettingsRegistry` و`SettingsService` وتطبيع تبويبات الإعدادات |
| `tests/test_meta_token_vault.py` | تشفير `Fernet` وتخزين `TokenVault` وفحص الحسابات |
| `tests/test_meta_client.py` | استعلامات Graph API `v21.0` ومؤشرات الأداء حسب الهدف |
| `tests/test_meta_publisher.py` | إنشاء حملات `PAUSED` والنشر العضوي وضوابط الأمان |
| `tests/test_enhanced_automation.py` | قواعد الجدولة، نشر الدفعات، ومراقب `Watchdog` |
| `tests/test_google_ads_client.py` | قوالب GAQL والمؤشرات المثرّاة ومصادقة OAuth |
| `tests/test_google_ads_builder.py` | استوديو CSV ثنائي النمط وإصلاح السياسات وتصدير Editor CSV |
| `tests/test_web_htmx.py` | مسارات `FastAPI + HTMX` والفرز والأعمدة وجميع تبويبات الإعدادات |
| `tests/test_ui_publishing.py` | مسارات `/ui/partials/publishing` وجدولة القواعد |
| `tests/test_av_studio.py` | `AudioStudioService` و`VideoStudioService` وموجّهات المزودين |
| `tests/test_video_studio_integration.py` | جسر `Remotion` وعزل مساحة العمل ومدققات القوالب |

## فحوصات Linting وCI/CD (`.github/workflows/ci-security.yml` و`docs.yml`)

- **فحص الشفرة:** `ruff check src tests` و`python -m compileall -q src tests web tools`.
- **الحوكمة والأمان:** فحص الأسرار في الملفات النصية (مع استثناء الخطوط الثنائية `.ttf`, `.otf`, `.woff`, `.woff2`)، والروابط النسبية، وروابط `file:///`، وعناوين IP، وصحة JSON/YAML، وتطابق `VERSION`.
- **البناء الصارم للتوثيق:** تشغيل `python -m mkdocs build --strict` داخل `ci-security.yml` و`docs.yml`.
