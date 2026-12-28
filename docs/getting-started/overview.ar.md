# نظرة عامة على المنصة

<span class="status-badge status-implemented">IMPLEMENTED</span>

Agent-Marketer إطار تشغيل مفتوح المصدر وبيئة تشغيل محلية تزوّد وكلاء
البرمجة بمهارات تسويقية متخصصة وأدوات وتكاملات وضوابط تشغيلية. يكتشف
الوكيل المضيف (Codex أو Claude Code أو أي عميل MCP آخر) مسارات العمل
التسويقية وينادي القدرات المحلية عبر MCP أو CLI أو Python SDK أو
HTTP/OpenAPI، مع موافقة بشرية قبل أي تغيير خارجي مؤثر.

جديد هنا؟ ابدأ بـ[التثبيت](installation.md) ثم جولة
[مشروعك الأول](first-project.md) — بدون مفاتيح API.

## الوحدات الأساسية

| الطبقة | الغرض | الملفات الأساسية | الحالة |
| :--- | :--- | :--- | :--- |
| **بيئة التشغيل وواجهات المضيف** | `MarketingRuntime` وCLI وخادم MCP وواجهة HTTP/OpenAPI | `src/agent_marketer/`، `pyproject.toml` | `IMPLEMENTED` |
| **محرك الذكاء الأساسي** | توجيه موحّد بين Gemini وOpenAI وLlamaCpp مع تبديل عند الفشل | `src/agent_marketer/ai/` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **مهارات الوكيل والتوجيه** | 13 مهارة تسويق وفيديو، سجل مهارات، بوابات أمان | `.agents/skills/`، `agent.md` | `IMPLEMENTED` |
| **لوحة التحكم المحلية** | مساحة FastAPI + HTMX باتجاه RTL ومركز إعدادات | `web/app.py`، `web/htmx/` | `IMPLEMENTED` |
| **TokenVault وOAuth** | بيانات اعتماد Meta/Google مشفّرة بـFernet ومسارات OAuth | `src/agent_marketer/integrations/` | `IMPLEMENTED` |
| **الإعلانات المدفوعة** | Google Ads GAQL واستوديو Editor CSV، ونشر Meta وقواعده ومراقبته | `tools/google_ads/`، `src/agent_marketer/modules/` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **مهارات SEO والنصوص** | فحص صفحات الهبوط وJSON-LD ونصوص الاستجابة المباشرة | `tools/seo_landing_audit.py`، `.agents/skills/tidyfactor-seo/` | `IMPLEMENTED` |
| **خط التنقيب B2B** | الاكتشاف وإزالة تكرار SQLite والتحقق وتصدير CRM CSV | `tools/prospect_pipeline.py`، `tools/scout/` | `IMPLEMENTED` |
| **استوديو الفيديو والصوت** | جسر فيديو Remotion وتوجيه الأصوات ومعالجة الصوت | `templates/remotion-brand-video-boilerplate/`، `toolchains/remotion/` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **التقارير التنفيذية** | `QAHERA-PRINT-001` بصيغ A4 HTML وPDF وDOCX وPPTX | `tools/google_ads/qahera_report_template.html`، `tools/doc-craft/` | `IMPLEMENTED` |

للاطلاع على نضج كل قدرة بدقة — كود أصلي مقابل مزوّد خارجي مقابل مسار
يدوي مقابل مخطط — راجع [مصفوفة القدرات](../product/capabilities.md).
