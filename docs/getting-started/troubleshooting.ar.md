# حل المشكلات

<span class="status-badge status-implemented">IMPLEMENTED</span>

## التثبيت والتشغيل الأول

| المشكلة | السبب | الحل |
| :--- | :--- | :--- |
| **التثبيت بطيء جدًا أو يفشل في حزم المتصفح** | ملف `requirements.txt` يسحب Playwright/Camoufox وحزمة الزحف كاملة | استخدم المسار الخفيف `pip install -e ".[web]"` من صفحة [التثبيت](installation.md) وأضف الحزم لاحقًا |
| **`python` بإصدار 3.10 أو أقدم** | بيئة التشغيل تتطلب Python 3.11+ | ثبّت Python 3.11+ واحذف `.venv` وأعد إنشاءها |
| **PowerShell يرفض `Activate.ps1`** | سياسة تنفيذ السكربتات | شغّل `Set-ExecutionPolicy -Scope Process RemoteSigned` ثم فعّل من جديد |
| **المنفذ 8000 مشغول** | خادم محلي آخر يستخدمه | شغّل uvicorn مع `--port 8001` وافتح ذلك المنفذ |
| **لوحة التحكم تطلب رمزًا** | متغير `AGENT_MARKETER_UI_TOKEN` مضبوط في `.env` | أدخل قيمته، أو ألغِ ضبطه للاستخدام المحلي فقط |
| **فشل اختبارات الصوت بسبب `ffmpeg`** | `ffmpeg` غير مثبّت | ثبّت `ffmpeg` أو تجاوز تلك المجموعة — غير لازمة للوحة التحكم |
| **سكربت داخل `tools/` يشتكي حزمة مفقودة** | السكربتات المستقلة قد تحتاج تبعيات قديمة | ثبّت `requirements.txt` أو الحزمة الاختيارية المقابلة إن وجدت |

## المزوّدون والتكاملات

| المشكلة | السبب | الحل |
| :--- | :--- | :--- |
| **`google-ads-mcp` خطأ `403: access_denied` في OAuth** | تطبيق GCP في وضع *Testing* وبريدك غير مدرج | أضف بريد دخول Google Ads ضمن **Test users** في Google Cloud Console |
| **خطأ حساب اختبار في Google Ads API** | مشروع GCP بلا فوترة سحابية مفعّلة لصلاحية Explorer | استخدم `pipeboard-ads` أو `adspirer-analytics` للحسابات الحية |
| **تعارض المنفذ `8080`** | `llama-cpp` يستخدمه افتراضيًا | اضبط `PORT=8090` عند تشغيل `google-ads-mcp` بوضع HTTP OAuth Proxy |
| **نفاد حصة Adspirer `15/15`** | بلوغ حد الخطة المجانية الشهري | وجّه الاستعلامات إلى `pipeboard-ads` أو GAQL المحلي |
| **خطأ مسار Hook في إضافة Antigravity** | التنفيذ يتم داخل `.agents/plugins/marketer/` | تأكد من وجود `safety_gate.py` بجوار `hooks.json` |

ما زلت عالقًا؟ افتح نقاشًا في
[GitHub Discussions](https://github.com/Alwkala-Digital-Labs/Agent-Marketer/discussions)
مع نظام التشغيل وإصدار Python ومسار التثبيت والأمر الذي فشل بالضبط —
ولا تلصق أبدًا رموز وصول أو قيم `.env`.
