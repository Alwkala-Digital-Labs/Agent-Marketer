# مشروعك الأول خطوة بخطوة

<span class="status-badge status-implemented">IMPLEMENTED</span>

**الوقت: نحو 10 دقائق. بدون حسابات إعلانية وبدون مفاتيح API.** تعتمد
هذه الجولة على البيانات الوهمية المرفقة داخل `data/examples/` لتجربة
المنظومة محليًا قبل ربط أي شيء حي، وتفترض إتمام
[التثبيت الخفيف](installation.md).

## 1. تشغيل لوحة التحكم المحلية

```bash
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```

افتح `http://127.0.0.1:8000/ui`. عند التشغيل الأول تُنشأ جداول SQLite
تلقائيًا وتُحمَّل القطاعات من `config/vertical_preset.yaml`.

**المتوقع:** تحميل مساحة عمل لوحة التحكم باتجاه RTL مع فلاتر العملاء
المحتملين (الدولة، القطاع، الحالة) وتنقّل بين الوحدات. قائمة فارغة في
هذه المرحلة أمر طبيعي — لم يتم اكتشاف شيء بعد.

> متغير `AGENT_MARKETER_UI_TOKEN` يهم فقط عند إتاحة اللوحة خارج
> `127.0.0.1`؛ في هذه الجولة يمكنك تركه غير مضبوط.

## 2. فحص جاهزية صفحة هبوط (SEO Preflight)

```bash
python tools/seo_landing_audit.py --url https://example.com
```

**المتوقع:** بطاقة نتائج JSON للقراءة فقط تغطي `<title>` ووصف meta
و`<h1>` والرابط الأساسي canonical و`hreflang` وOpenGraph وJSON-LD
وزمن `TTFB`، مع نتيجة لكل فحص. هذه الخطوة تقرأ الصفحة فقط ولا تغيّر
شيئًا.

## 3. تصدير بيانات تجريبية إلى أنظمة CRM

```bash
python tools/export_crm.py --input data/examples/sample_prospects.csv --format all
```

**المتوقع:** خمسة ملفات CSV داخل `data/crm_exports/` — HubSpot
(شركات وجهات اتصال) وZoho وSalesforce وجهات اتصال Google. مجلد المخرجات متجاهَل في
Git، فلا تلوّث الصادرات التجريبية المستودع أبدًا.

## الخطوات التالية

- اربط مضيف وكيل: [Codex](../integrations/codex.md) أو
  [Claude Code](../integrations/claude-code.md) عبر MCP.
- اعرف ما هو منفّذ فعليًا مقابل الخارجي أو المخطط:
  [مصفوفة القدرات](../product/capabilities.md).
- توقفت عند خطوة؟ راجع [حل المشكلات](troubleshooting.md) قبل فتح issue.
