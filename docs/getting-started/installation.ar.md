# التثبيت والإعداد

<span class="status-badge status-implemented">IMPLEMENTED</span>

اختر أصغر مسار يناسب هدفك. يمكنك إضافة الحزم الاختيارية (extras) لاحقًا؛
لا شيء في هذه الصفحة يتطلب بيانات اعتماد لمنصات إعلانية.

| المسار | لمن | ماذا يثبّت |
| :--- | :--- | :--- |
| **خفيف (يُنصح به أولًا)** | بيئة التشغيل، CLI، لوحة التحكم المحلية، الأمثلة التجريبية | النواة + حزمة `web` |
| **كامل** | الزحف، اكتشاف المتصفح، توليد المستندات، خادم MCP | كل الحزم الاختيارية |
| **مطوّر** | المساهمة، الاختبارات، بناء التوثيق | الكامل + حزمة `dev` |

## المتطلبات الأساسية

- **Python 3.11+** (تم التحقق على Python 3.12 في ويندوز و3.11 في أوبونتو CI).
- **Git** لاستنساخ المستودع.
- *(اختياري، حسب الوحدة)* أداة **`uv`** لخادم Google Ads MCP،
  و**Node.js** لأدوات فيديو Remotion، و**`ffmpeg`** لمعالجة الصوت.

## المسار الخفيف

```bash
git clone https://github.com/Alwkala-Digital-Labs/Agent-Marketer.git
cd Agent-Marketer
python -m venv .venv
```

فعّل البيئة الافتراضية وثبّت الحزم:

=== "Windows (PowerShell)"
    ```powershell
    .venv\Scripts\Activate.ps1
    pip install -e ".[web]"
    copy .env.example .env
    ```

=== "Linux / macOS"
    ```bash
    source .venv/bin/activate
    pip install -e ".[web]"
    cp .env.example .env
    ```

ثم تابع إلى [مشروعك الأول](first-project.md). لا حاجة لأي مفاتيح API
لإتمام الجولة التجريبية بالبيانات الوهمية.

## المسار الكامل

```bash
pip install -e ".[all]"
```

يضيف هذا حزم `crawl` و`browser` و`reports` و`mcp` فوق المسار الخفيف.
يمكن أيضًا تثبيت حزم بعينها، مثل `pip install -e ".[web,mcp]"`.

يبقى ملف `requirements.txt` قائمةً شاملة قديمة تستخدمها بعض السكربتات
المستقلة داخل `tools/` (التنقيب والاستكشاف). فضّل حزم الباقة في الإعدادات
الجديدة، ولا تثبّت `requirements.txt` إلا إذا طلب سكربت داخل `tools/`
حزمة غير موجودة في أي extra بعد.

## مسار المطوّر

```bash
pip install -e ".[all,dev]"
pip install -r requirements-docs.txt
```

## التحقق من التثبيت

```bash
python -m pytest -q tests/
```

النتيجة المتوقعة: **نجاح كل الاختبارات**. العدد الدقيق يزيد مع كل إصدار،
لذلك لا يُكتب هنا كرقم ثابت. إذا فشلت اختبارات الصوت بسبب غياب
`ffmpeg`، ثبّته أو تجاوز تلك المجموعة — فهي غير لازمة لجولة لوحة
التحكم. راجع [حل المشكلات](troubleshooting.md) لأعطال التثبيت الشائعة.
