# Core AI Engine (`AIEngine`)

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

**Agent-Marketer** includes a provider-agnostic AI engine mounted at `MarketingRuntime.ai` (`src/agent_marketer/ai/`). It unifies LLM calls across paid-ads builders, video voiceover scripting, SEO/CRO helpers, and the HTMX dashboard without coupling runtime modules to a single vendor SDK.

## Architecture

| Module | Responsibility |
| :--- | :--- |
| `src/agent_marketer/ai/types.py` | Provider-neutral dataclasses (`AIRequest`, `AIResponse`, `Message`, `ProviderHealth`, `TokenUsage`, `ToolCall`, `ToolSpec`) |
| `src/agent_marketer/ai/providers.py` | Concrete adapters: `GeminiProvider`, `OpenAIProvider`, and `LlamaCppProvider` (local OpenAI-compatible endpoint) |
| `src/agent_marketer/ai/router.py` | `ProviderRouter` with priority ordering (`AI_PROVIDER_ORDER`), dynamic model overrides, circuit-breaker failover, and SQLite telemetry (`ai_request_log`) |
| `src/agent_marketer/ai/agent_loop.py` | `AIEngine`, `ToolRegistry` (`seo_audit_url`, `prospects_summary`, `validate_google_ads_plan`), and bounded `AgentLoop` with Pydantic schema self-repair |

## Configuration Keys

Manage keys either in `.env` or through the encrypted Settings Hub (`/ui/partials/system?tab=ai`):

| Key | Default | Description |
| :--- | :--- | :--- |
| `AI_PROVIDER_ORDER` | `gemini,openai,llamacpp` | Comma-separated failover order |
| `GEMINI_API_KEY` | — | Google AI Studio key |
| `AI_GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model override |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `AI_OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model override |
| `LLAMA_CPP_BASE_URL` | `http://127.0.0.1:8317/v1` | Local OpenAI-compatible server URL |
| `LLAMA_CPP_MODEL` | — | Local loaded model identifier |

## Health Check CLI

```powershell
agent-marketer ai health
```

Recent request telemetry (`provider`, `model`, `status`, `latency_ms`) is persisted in the local SQLite database (`ai_request_log`) and rendered inside the **AI Models & Providers** tab in the HTMX Settings Hub without storing raw secrets.
