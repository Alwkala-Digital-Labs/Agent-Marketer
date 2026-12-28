# لوحة التحكم الموحّدة (<bdi dir="ltr">FastAPI + HTMX</bdi>)

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

بدءاً من `v0.17.0` وتوسعاً في `v0.18.0`، يقدّم **Agent-Marketer** واجهة ويب موحّدة عربية/إنجليزية بالوضع النهاري والداكن مبنية على **FastAPI + HTMX** (`web/app.py`، `web/htmx_routes.py`، `web/htmx/`).

## التشغيل وضوابط الأمان

```powershell
pip install -e ".[web]"
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```

- عنوان الواجهة: `http://127.0.0.1:8000/ui` (أو `/`).
- **حماية الدخول:** اضبط `AGENT_MARKETER_UI_TOKEN` في `.env` عند إتاحة الواجهة خارج `127.0.0.1`.
- **حماية CSRF:** تتطلب الإجراءات المغيّرة للحالة ترويسة `X-CSRF-Token` (`UI_CSRF_TOKEN`).
- **الجلب عند التشغيل فقط (`run=1`):** لا تُنفَّذ استعلامات منصات الإعلانات الحية إلا بأمر صريح من المشغّل حفاظاً على حصص الـ API.

## وحدات `HTMX` (13 وحدة)

| الوحدة (`web/htmx/`) | المسار | الوظيفة |
| :--- | :--- | :--- |
| `overview.py` | `/ui/partials/overview` | شريط المسارات الـ 7، ملخص المحفظة، الرسم البياني، وآخر النشاطات |
| `accounts.py` | `/ui/partials/vault` | حالة `TokenVault` متعددة المنصات، الفحص الحيّ، المزامنة، وتصدير CSV |
| `campaigns.py` | `/ui/partials/campaigns`, `/adsets`, `/ads` | مؤشرات Meta حسب هدف الحملة، شارات `ABO`/`CBO`، التوسيع المتداخل، والفرز |
| `google_ads.py` | `/ui/partials/google/accounts`, `/campaigns`, `/keywords` | مزامنة GAQL للقراءة فقط، رصد هدر كلمات البحث، وتصدير الكلمات السلبية |
| `google_builder.py` | `/ui/partials/google/csv` | استوديو CSV ثنائي النمط (`Easy Mode` بالذكاء الاصطناعي + `Advanced Mode`) |
| `publishing.py` | `/ui/partials/publishing` | حملات Meta بحالة `PAUSED`، النشر العضوي، جدولة الدفعات، وقواعد التوقيت |
| `video_studio.py` | `/ui/partials/video-studio` | فحص `FFmpeg`/`Node.js`/الخطوط العربية، وفاحص `shots.csv` و`plan.json` |
| `studio.py` | `/ui/partials/studio` | إجراءات الاستوديو التفاعلية بترويسة `X-CSRF-Token` الموحّدة |
| `prospects.py` | `/ui/partials/prospects` | تصفية عملاء B2B في SQLite وتشغيل مهام الاكتشاف وتصدير CRM |
| `seo.py` | `/ui/partials/seo` | بطاقة فحص `TTFB` و`OpenGraph` و`Schema.org` |
| `reports.py` | `/ui/partials/reports` | مستعرض تقارير `QAHERA-PRINT-001` بصيغة A4 HTML |
| `settings.py` | `/ui/partials/system?tab=...` | مركز الإعدادات وفق Clean Architecture (`SettingsRegistry` + `SettingsService`) |
| `common.py` | — | أدوات الفرز `sort_rows()` وتخصيص الأعمدة `col_preset_options()` وحماية CSRF |

## تبويبات مركز الإعدادات (`VALID_TABS`)

1. **`general`** — الهوية (`APP_NAME`, `AGENCY_NAME`, `APP_LOGO_URL`)، اللغة، المظهر، اللون الرئيسي، و`OAUTH_BRIDGE_BASE_URL`.
2. **`ai`** *(alias قديم: `runtime`)* — مفاتيح `AIEngine`، أولوية التبديل، فحص الجاهزية، وسجل `ai_request_log`.
3. **`integrations`** — مفاتيح وحالة `Serper` و`Tavily` و`Pipeboard Ads` و`Adspirer Analytics`.
4. **`video`** — `DEFAULT_VIDEO_PROVIDER`، `DEFAULT_VOICE_PROVIDER`، `VOICE_PROVIDER_ORDER`، نماذج Veo/TTS، ومسار `REMOTION_RUNTIME_ROOT`.
5. **`google`** — ربط Google Ads OAuth 2.0، وDeveloper Token، وMCC، ورابط Google Ads Editor.
6. **`meta`** — معرّف وسر تطبيق Meta، رابط OAuth، معرّف Business الافتراضي، وفحص الصلاحيات.
7. **`doctor`** — تشخيص بيئة Python والحزم والمهارات وأسماء خوادم MCP للقراءة فقط.
