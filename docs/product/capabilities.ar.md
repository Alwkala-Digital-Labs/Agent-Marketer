# مصفوفة القدرات ومستوى النضج

<span class="status-badge status-implemented">IMPLEMENTED</span>

تميّز هذه المصفوفة بين كود المستودع والمهارات والموصلات الخارجية واتجاه نظام التشغيل طويل المدى. قد يعتمد توفر القدرة على الحزم الاختيارية والاعتمادات وصلاحيات حساب المزود ودعم المضيف.

| القدرة | الموجود اليوم | مستوى النضج والحدود |
| --- | --- | --- |
| **Runtime وواجهات المضيف** | `MarketingRuntime` وPython SDK وCLI وMCP `stdio` وHTTP/OpenAPI Sidecar | `IMPLEMENTED`؛ لا يدير Runtime دورة حياة وكيل المضيف |
| **محرك الذكاء الاصطناعي (`AIEngine`)** | `src/agent_marketer/ai/` (`Gemini`, `OpenAI`, `LlamaCpp`)، توجيه تلقائي، `ai_request_log`، و`AgentLoop` | `IMPLEMENTED`؛ المفاتيح السحابية اختيارية مع خادم `llama.cpp` المحلي |
| **لوحة التحكم الموحّدة `FastAPI + HTMX`** | 13 وحدة في `web/htmx/`، و6+1 تبويبات إعدادات، وضابط `run=1`، وحماية CSRF | `IMPLEMENTED` |
| **محفظة `TokenVault` المشفرة وجسر OAuth** | SQLite مشفرة بـ `Fernet` (`meta`, `google_ads`)، ومسارات OAuth، وجسر PHP بدون تخزين | `IMPLEMENTED` |
| **استوديو Google Ads وGAQL** | `GoogleAdsClient`، و`GoogleAdsBuilder` ثنائي النمط، وتصدير `Editor CSV` بحالة `Paused` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **نشر Meta والقواعد وWatchdog** | `MetaPublisherService`، وقواعد `adrules_library`، و`Watchdog`، و`meta-organic-publishing` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **استوديو الفيديو والصوت وجسر `Remotion`** | `alwkala-video-studio`، و`remotion-brand-video-studio`، و`VideoStudioService`، و`AudioStudio`، و`av_providers.py` | `IMPLEMENTED`؛ التوليد المدفوع (`Veo`/`custom_http`) يتطلب مفاتيح وموافقة |
| **اكتشاف المهارات وتوجيهها** | يعرض `SkillsRegistry` مهارات `.agents/skills/` ويفحصها ويحمل مراجعها ويطابق النية | `IMPLEMENTED`؛ المطابقة معجمية/تعتمد البيانات الوصفية وليست مخططاً ذاتياً |
| **SEO التقني** | `tools/seo_landing_audit.py` وخدمة SEO ومهارة `tidyfactor-seo` | `IMPLEMENTED`؛ فحوص قراءة فقط للروابط العامة والملفات ضمن حدود مساحة العمل |
| **تنقيب B2B** | أدوات الاكتشاف وScout وخط SQLite واستعلام/تصدير Runtime | `IMPLEMENTED` على مستوى أدوات المستودع؛ الزحف الخارجي يتطلب أدوات اختيارية ومصادر عامة |
| **Google Ads** | مهارة وقوالب GAQL وGoogle Ads MCP ومسارات Ads Editor | `EXTERNAL INTEGRATION` / `MANUAL WORKFLOW`؛ القراءة والكتابة تتوقفان على إعداد المزود والموافقة |
| **Meta Ads** | مهارة ومسارات Pipeboard وAdspirer | `EXTERNAL INTEGRATION`؛ الوصول والتحليلات والكتابة تعتمد على نطاقات المزود الخارجي |
| **OpenAI / ChatGPT Ads** | مهارة تخطيط وقائمة مراجعة وتحليل البيانات المصدّرة وإعداد التقارير | `MANUAL / EXPORT WORKFLOW`؛ لم يتحقق المشروع من عقد API/MCP عام |
| **التقارير والمستندات** | QAHERA HTML ومسارات `doc-craft` لـPDF/DOCX/PPTX | `IMPLEMENTED`؛ إنشاء التقرير يكتب ملفاً محلياً |
| **مبادئ السلامة والموافقة** | وضع Runtime للقراءة فقط وخطاف موافقة وفحوص SSRF/المسارات وخطاف أوامر | أدوات أساسية `IMPLEMENTED`؛ عزل أوامر المضيف وإنفاذ المزود مسؤولية خارجية |
| **التدقيق الدائم والتنسيق بين المضيفين** | خطاف أحداث ومهام HTTP محدودة داخل العملية | `PLANNED`؛ لا يوجد سجل دائم أو مجدول دائم أو دورة تشغيل مكتملة |
| **سجل موحد للموصلات والقدرات** | سجل مهارات ومسارات مزودين خاصة | `PLANNED`؛ لا يوجد سجل موحد أو إدارة دورة اعتماد لكل المزودين |
| **تقييم الوكلاء ودورة النشر** | اختبارات وحدات ومسارات توثيق | `PLANNED`؛ لا يوجد إطار تقييم جاهز للإصدار أو مدير نشر موحد |

### معاني الحالات

- **IMPLEMENTED:** يوجد كود في المستودع ومسار تحقق محلي.
- **EXTERNAL INTEGRATION:** يتطلب خدمة خارجية معدّة بشكل مستقل ويخضع لشروط المنتج وواجهته الحالية.
- **MANUAL / EXPORT WORKFLOW:** يجهز Agent-Marketer العمل أو يحلله، ويطبّق المستخدم التغييرات من واجهة المزود.
- **PLANNED:** ليست قدرة منتج مدعومة اليوم.

راجع [رؤية المنتج](vision.ar.md) لمعمارية إطار التشغيل المستهدفة و[خارطة تطوير المنتج](product-roadmap.ar.md) لترتيب سد الفجوات.
