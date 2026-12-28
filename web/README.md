# لوحة التحكم والتنقيب المحلية (`FastAPI + HTMX`)

## التشغيل

من جذر المشروع (بعد تثبيت `pip install -e ".[web]"`):

```powershell
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```

- **الواجهة الموحّدة (`FastAPI + HTMX` RTL + Dark Mode + AR/EN + تخصيص الهوية والألوان):** `http://127.0.0.1:8000/` (و`/ui`)
  - لوحة التحكم — `TokenVault` (حسابات Meta وGoogle بشارات المنصة، الإنفاق، الرصيد، والنتائج) + رسم بياني SVG + أحدث النشاطات
  - **Meta Ads ▾:**
    - الحسابات (`/ui/partials/vault`) — فحص حيّ مفصّل (التمويل/الرصيد المتاح، المنصرف الكلي، سقف الإنفاق، والمنطقة الزمنية)، مزامنة محفظة الأعمال، فرز وتخصيص الأعمدة (`all`/`perf`/`cost`)، وتصدير CSV
    - الحملات (`/ui/partials/campaigns`) — شريط مراقبة الحساب المعزول عن الأخطاء + 4 كروت KPI بالعملة + جلب عند التشغيل فقط (`run=1`) + نتائج حسب هدف الحملة (`OUTCOME_ENGAGEMENT`/`CONVERSATIONS`، المبيعات، العملاء) + تمييز `ABO`/`CBO` + جداول متداخلة للمجموعات الإعلانية (`/ui/partials/adsets`) والإعلانات (`/ui/partials/ads`)
  - **Google Ads ▾:**
    - الحسابات (`/ui/partials/google/accounts`) — ربط Customer IDs، فحص `GAQL` حيّ، حالة الكاش، ورابط تحميل Google Ads Editor
    - الحملات (`/ui/partials/google/campaigns`) — جلب عند التشغيل فقط (`run=1`) + مجموعات إعلانية متداخلة + مؤشرات `Results` و`Cost/Result` و`CPC` و`CPM` + الفرز وتخصيص الأعمدة + تقرير `QAHERA` + تصدير `Paused` CSV
    - كلمات البحث (`/ui/partials/google/keywords`) — رصد عبارات الهدر (`search_term_waste`) وتصدير كلمات سلبية (`Negative Exact`)
    - أدوات CSV (`/ui/partials/google/csv`) — استوديو بناء حملات Google Ads ثنائي النمط (`Easy Mode` بالـ AI Engine + `Import` + `Advanced Mode` لتحرير الحملات والـ RSA والكلمات والإضافات وتصدير `Editor CSV` بحالة `Paused` + رابط تحميل Google Ads Editor)
  - **مشترك ▾:**
    - التقارير — معرض تقارير `QAHERA` مع المعاينة والتحميل والتوليد
    - العملاء — بحث واكتشاف مرن لجميع نماذج الأعمال (`custom_query` / `custom_country`) + سجل التشغيلات + تصدير CSV
    - السيو — بطاقة فحص تقني بصرية (`TTFB`, `OpenGraph`, `Schema.org`)
    - استوديو الفيديو (`/ui/partials/video-studio`) — فحص جاهزية `FFmpeg`/`Node.js`/الخطوط العربية، فاحص قائمة اللقطات (`Shot List CSV`)، وفاحص خطط المونتاج (`plan.json` / `plan.yaml`)
    - النظام (`/ui/partials/system`) — 6 تبويبات متخصصة وفق `Clean Architecture`: **إعدادات عامة** (اسم التطبيق، الوكالة، الشعار، اللغة، المظهر، اللون الرئيسي، وجسر OAuth)، **النماذج والمزودون** (LLM + صحة المزودين + `اختبار AI`)، **التكاملات** (`Serper`, `Tavily`, `Pipeboard Ads`, `Adspirer Analytics`)، **Google Ads**، **Meta Ads**، و**تشخيص البيئة (`doctor`)**
- **مسارات OAuth الموحّدة وجسر الوكالات:**
  - Meta OAuth: `/auth/meta/login`، `/auth/meta/callback`، `/auth/meta/status`
  - Google Ads OAuth: `/auth/google/login`، `/auth/google/callback`، `/auth/google/status`
  - جسر النطاق المستقل لأي وكالة: [tools/oauth_bridge/callback.php](../tools/oauth_bridge/callback.php) (عبر `OAUTH_BRIDGE_BASE_URL` و`AGENCY_NAME`)

> **الأمان:** عند ضبط `AGENT_MARKETER_UI_TOKEN` في `.env`، تُحمى جميع مسارات `/ui*` برمز Bearer (`Authorization: Bearer <token>` أو `?token=<token>`).

## ما تم تنفيذه

- لوحة عربية RTL.
- اختيار الدول السبع: السعودية، الإمارات، الكويت، عُمان، ليبيا، قطر، مصر.
- اختيار فئات متعددة.
- بحث وتصفية المرشحين حسب الاسم والموقع والحالة.
- ملخص إحصائي وسجل آخر التشغيلات.
- تصدير CSV.
- تشغيل غير متزامن مع `job_id` وحالة تقدم.
- قراءة قاعدة `data/prospects/prospect_pipeline.sqlite3` دون تعديل ملفات وكيل الجمع.

## الحالة الحالية

قوائم الدول والفئات والواجهة عامة، لكن موصل الاكتشاف الحالي في `tools/` ما زال
محدودًا بعُمان وليبيا. يجب توسيع موصل Playwright وطبقة الإدخال إلى الدول الأخرى
قبل اعتبار تشغيلها مكتملًا. الواجهة تعرض فشل الموصل بوضوح بدل تسجيل بيانات غير مؤكدة.
