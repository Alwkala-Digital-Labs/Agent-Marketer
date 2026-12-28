# وكيل التسويق الذكي — <bdi dir="ltr">Agent-Marketer</bdi>

<div class="qhr-hero-frame">
  <img src="assets/agent-marketer-hero.jpg" alt="Agent-Marketer — منصة استخبارات التسويق وعمليات النمو">
</div>

**منصة ذكاء تسويقي وعمليات نمو مدعومة بالذكاء الاصطناعي تربط أبحاث السوق، والاستحواذ الإعلاني المدفوع، والتنقيب التجاري B2B، وصناعة القرار التنفيذي في مسار عمل واحد قابل للتدقيق.**

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>
<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

- **من بيانات التسويق إلى القرارات التجارية.**
- **من الأدوات المتفرقة إلى مسارات عمل مترابطة.**
- **من مخرجات الذكاء الاصطناعي العامة إلى التنفيذ المدعوم بالأدلة.**

**ابدأ من هنا:** [التثبيت في 5 دقائق](getting-started/installation.md) ·
[مشروعك الأول — بدون مفاتيح API](getting-started/first-project.md) ·
[ما الذي يعمل فعليًا اليوم](product/capabilities.md)

<div class="qhr-pillar-grid">
  <a class="qhr-pillar-card" href="marketing-intelligence/market-research/">
    <span class="qhr-pillar-title">استخبارات السوق</span>
    <span class="qhr-pillar-desc">أبحاث السوق، تحليل المنافسين، تحديد ICP، وفحص الـ SEO.</span>
  </a>
  <a class="qhr-pillar-card" href="paid-acquisition/google-ads/">
    <span class="qhr-pillar-title">الاستحواذ المدفوع</span>
    <span class="qhr-pillar-desc">تدقيق وتحسين Google Ads وMeta Ads وتصدير Editor CSV.</span>
  </a>
  <a class="qhr-pillar-card" href="prospecting/prospecting-overview/">
    <span class="qhr-pillar-title">التنقيب التجاري B2B</span>
    <span class="qhr-pillar-desc">اكتشاف ثلاثي الطبقات، توثيق SQLite، إثراء Scout، وتصدير CRM.</span>
  </a>
  <a class="qhr-pillar-card" href="operations/daily-workflows/">
    <span class="qhr-pillar-title">عمليات التسويق</span>
    <span class="qhr-pillar-desc">وكلاء بالأدوار، بوابات الأمان، ومسارات الموافقة البشرية.</span>
  </a>
  <a class="qhr-pillar-card" href="executive-intelligence/reporting/">
    <span class="qhr-pillar-title">الذكاء التنفيذي</span>
    <span class="qhr-pillar-desc">تقارير QAHERA-PRINT-001 A4 ومحرك مستندات doc-craft.</span>
  </a>
  <a class="qhr-pillar-card" href="architecture/ai-engine/">
    <span class="qhr-pillar-title">محرك الذكاء الاصطناعي</span>
    <span class="qhr-pillar-desc">توجيه موحّد بين Gemini وOpenAI وLlamaCpp بالتبديل التلقائي.</span>
  </a>
  <a class="qhr-pillar-card" href="architecture/htmx-dashboard/">
    <span class="qhr-pillar-title">لوحة تحكم HTMX</span>
    <span class="qhr-pillar-desc">واجهة عربية/داكنة موحّدة، TokenVault، استوديو الإعلانات، و7 تبويبات إعدادات.</span>
  </a>
  <a class="qhr-pillar-card" href="content-and-cro/video-studio/">
    <span class="qhr-pillar-title">استوديو الفيديو وRemotion</span>
    <span class="qhr-pillar-desc">مكتبة حركة ريلز عربية، مزودو Veo/Flow، ومزج صوتي ثلاثي الطبقات.</span>
  </a>
</div>

تم تطوير المنظومة وإدارتها بواسطة **[شركة الوكالة للحلول الرقمية — Alwkala](https://alwkala.com)** بالتعاون مع شركاء المنظومة التعليمية والتقنية **[digital360.work](https://digital360.work)** و**[ePlusWeb.com](https://eplusweb.com)**.

## الفصل بين المنتج والخدمات ومنظومة الشركاء

تحافظ المنظومة على فصل واضح بين **المنتج التقني** و**الخدمات والتراخيص والمسار التعليمي**:

| الكيان / المسار | الدور المحدد | النطاق |
| :--- | :--- | :--- |
| **Agent-Marketer** | **المنتج التقني** | المنصة البرمجية، أدوات بايثون، موصلات MCP، المهارات، ومحرك `QAHERA-PRINT-001` |
| **Alwkala (شركة الوكالة)** | **المطور والمشغل ومقدم الخدمات** | مطوّر المنتج، المشغّل الداخلي، ومقدم خدمات التسويق والتنفيذ للعملاء |
| **Commercial Licensing** | **الترخيص التجاري** | يمنح الشركات والوكالات ترخيصاً تجارياً لاستخدام المنظومة وتشغيلها (`COMMERCIAL_LICENSE.md`) |
| **Community & Education** | **الاستخدام المجتمعي والتعليمي** | نطاق استخدام مجتمعي (`AGPL-3.0`) للتدريب والتعلم مع **[digital360.work](https://digital360.work)** (*المسار التعليمي*) و**[ePlusWeb.com](https://eplusweb.com)** (*الشريك التقني*) |
| **Business Mentoring** | **خدمة الإرشاد والاستشارات** | خدمة استشارية وتوجيهية تستفيد من قدرات `Agent-Marketer` كأداة دعم قرار |

## المعمارية العامة في لمحة

```mermaid
flowchart LR
    U["المشغّل / الوكالة"] --> AG["MarketingRuntime (v0.18.0) + لوحة HTMX"]
    AG --> AI["AIEngine (Gemini / OpenAI / LlamaCpp)"]
    AG --> PA["الإعلانات المدفوعة (Google / Meta / TokenVault / CSV Studio)"]
    AG --> VS["استوديو الفيديو والصوت (Remotion / Veo / FFmpeg)"]
    AG --> BP["التنقيب B2B (Scout + SQLite) وSEO"]
    AG --> EX["التقارير التنفيذية (QAHERA-PRINT-001 + doc-craft)"]
```

## ابدأ حسب دورك

| الفئة المستفيدة | نقطة البداية | المخرجات الرئيسية |
| :--- | :--- | :--- |
| **المؤسسون وأصحاب الأعمال** | [رؤية المنتج](product/vision.md) · [نماذج الأعمال](product/business-models.md) | وضوح اقتصاديات الوحدة، مؤشرات النمو، خطط مدعومة بالأدلة |
| **مديرو تسويق الأداء** | [إعلانات جوجل](paid-acquisition/google-ads.md) · [إعلانات ميتا](paid-acquisition/meta-ads.md) | تقليص الهدر، تدقيق التتبع، ملفات Editor CSV، ومجلس الميزانيات |
| **فرق مبيعات B2B** | [نظرة عامة على التنقيب](prospecting/prospecting-overview.md) · [التصدير للـ CRM](prospecting/crm-export.md) | قوائم جهات موثقة، إزالة التكرار في SQLite، وتصدير CRM |
| **الوكالات والمستشارون** | [مسارات عمل الوكالة](operations/agency-workflows.md) · [الترخيص التجاري](commercial/commercial-license.md) | إجراءات متعددة العملاء وتقارير `QAHERA-PRINT-001` |
| **المدربون والمتعلمون** | [الاستخدام المجتمعي](education/community-usage.md) · [مسار التعلم](education/learning-path.md) | ورش تطبيقية للتسويق بالذكاء الاصطناعي مع `digital360.work` و`ePlusWeb.com` |
| **المهندسون والمطورون** | [نظرة عامة معمارية](architecture/system-overview.md) · [إعداد التطوير](development/development-setup.md) | مهارات معيارية، أدوات بايثون، لوحة FastAPI، واختبارات `pytest` |
