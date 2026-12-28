# محرك الذكاء الاصطناعي الموحّد (<bdi dir="ltr">AIEngine</bdi>)

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

يضم **Agent-Marketer** محرك ذكاء اصطناعي موحّداً ومحايداً للمزودين عبر `MarketingRuntime.ai` (`src/agent_marketer/ai/`). يوحّد المحرك استدعاءات النماذج عبر منشئ حملات Google Ads، وتوليد نصوص التعليق الصوتي، وأدوات SEO/CRO، ولوحة التحكم `HTMX` دون ربط النظام بمزود واحد.

## المعمارية

| الملف | المسؤولية |
| :--- | :--- |
| `src/agent_marketer/ai/types.py` | نماذج البيانات المحايدة (`AIRequest`, `AIResponse`, `Message`, `ProviderHealth`, `TokenUsage`, `ToolCall`, `ToolSpec`) |
| `src/agent_marketer/ai/providers.py` | محولات `GeminiProvider` و`OpenAIProvider` و`LlamaCppProvider` (نقطة اتصال محلية متوافقة مع OpenAI) |
| `src/agent_marketer/ai/router.py` | `ProviderRouter` بترتيب أولوية (`AI_PROVIDER_ORDER`) وتجاوز ديناميكي للنماذج وقاطع دائرة وسجل `ai_request_log` |
| `src/agent_marketer/ai/agent_loop.py` | `AIEngine` و`ToolRegistry` (`seo_audit_url`, `prospects_summary`, `validate_google_ads_plan`) وحلقة `AgentLoop` مع إصلاح مخطط Pydantic تلقائياً |

## مفاتيح الإعداد

يمكن ضبط المفاتيح عبر `.env` أو من تبويب **النماذج والمزودون** داخل لوحة التحكم (`/ui/partials/system?tab=ai`):

| المفتاح | القيمة الافتراضية | الوصف |
| :--- | :--- | :--- |
| `AI_PROVIDER_ORDER` | `gemini,openai,llamacpp` | ترتيب الانتقال التلقائي مفصولاً بفاصلة |
| `GEMINI_API_KEY` | — | مفتاح Google AI Studio |
| `AI_GEMINI_MODEL` | `gemini-2.5-flash` | نموذج Gemini المعتمد |
| `OPENAI_API_KEY` | — | مفتاح OpenAI API |
| `AI_OPENAI_MODEL` | `gpt-4o-mini` | نموذج OpenAI المعتمد |
| `LLAMA_CPP_BASE_URL` | `http://127.0.0.1:8317/v1` | رابط خادم النموذج المحلي |
| `LLAMA_CPP_MODEL` | — | معرّف النموذج المحلي المحمّل |

## فحص الجاهزية عبر CLI

```powershell
agent-marketer ai health
```

تُحفظ بيانات القياس (`provider`, `model`, `status`, `latency_ms`) في جدول `ai_request_log` محلياً وتُعرض داخل تبويب الإعدادات دون تخزين أي مفاتيح سرية.
