# Capability and Maturity Matrix

<span class="status-badge status-implemented">IMPLEMENTED</span>

This matrix distinguishes code in this repository from skills, external connectors, and the long-term operating-system direction. Availability can depend on optional packages, credentials, provider account access, and host support.

| Capability | What exists now | Maturity / boundary |
| --- | --- | --- |
| **Agent runtime and host interfaces** | `MarketingRuntime`, Python SDK, CLI, MCP `stdio`, HTTP/OpenAPI Sidecar | `IMPLEMENTED`; local runtime does not orchestrate the host agent lifecycle |
| **Core AI Engine (`AIEngine`)** | `src/agent_marketer/ai/` (`Gemini`, `OpenAI`, `LlamaCpp`), failover router, `ai_request_log`, `AgentLoop` | `IMPLEMENTED`; external LLM keys optional when using local `llama.cpp` |
| **Unified `FastAPI + HTMX` Dashboard** | 13 modules in `web/htmx/`, 6+1 Settings Hub tabs, `run=1` zero-auto-fetch, CSRF & UI token guards | `IMPLEMENTED` |
| **Encrypted `TokenVault` & OAuth Bridge** | Fernet-encrypted SQLite vault (`meta`, `google_ads`), `/auth/{meta,google}/*`, PHP relay (`tools/oauth_bridge/`) | `IMPLEMENTED` |
| **Google Ads Studio & GAQL** | `GoogleAdsClient`, `GoogleAdsBuilder` (`Easy/Advanced Mode`), Editor CSV compilation (`Paused` default) | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **Meta Publishing, Rules & Watchdog** | `MetaPublisherService`, `adrules_library`, `Watchdog`, `meta_inbox_automation_pack.yaml`, `meta-organic-publishing` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **Video & Audio Studio (`Remotion` Bridge)** | `alwkala-video-studio`, `remotion-brand-video-studio`, `VideoStudioService`, `AudioStudio`, `av_providers.py`, `toolchains/remotion/` | `IMPLEMENTED`; paid generation (`Veo`/`custom_http`) requires keys & approval |
| **Skill discovery and routing** | `SkillsRegistry` lists, inspects, loads references, and resolves intent from `.agents/skills/` | `IMPLEMENTED`; routing is lexical/metadata based, not an autonomous planner |
| **Technical SEO** | `tools/seo_landing_audit.py`, runtime SEO service, `tidyfactor-seo` skill | `IMPLEMENTED`; read-only checks, public URLs/files within configured boundaries |
| **B2B prospecting** | Discovery scripts, Scout, SQLite pipeline, runtime query/export | `IMPLEMENTED` across repository tools; external crawling depends on optional tools and public sources |
| **Google Ads** | Skill, GAQL templates, Google Ads MCP and Editor workflows | `EXTERNAL INTEGRATION` / `MANUAL WORKFLOW`; specific reads/writes depend on provider configuration and approval |
| **Meta Ads** | Skill, Pipeboard and Adspirer workflows | `EXTERNAL INTEGRATION`; access, analytics and write capability depend on external provider scopes |
| **OpenAI / ChatGPT Ads** | Planning skill, review checklist, exported-data analysis and reporting workflow | `MANUAL / EXPORT WORKFLOW`; no public API/MCP contract verified by this project |
| **Reports and document outputs** | QAHERA HTML, `doc-craft` PDF/DOCX/PPTX workflows | `IMPLEMENTED`; report rendering writes local artifacts |
| **Safety and approval primitives** | Read-only runtime mode, approval hook, SSRF/path checks, command safety hook | `IMPLEMENTED` primitives; host command sandbox and provider enforcement remain external responsibilities |
| **Durable audit and cross-host orchestration** | Event hook and limited in-process HTTP jobs | `PLANNED`; persistent audit history, durable scheduler, and run lifecycle are not yet provided |
| **Universal connector/capability registry** | Skills registry and provider-specific workflows | `PLANNED`; there is no normalized registry/credential lifecycle for all providers |
| **Agent evaluation and deployment lifecycle** | Unit tests and documentation workflows | `PLANNED`; no release-grade agent evaluation harness or unified deployment manager yet |

### Status vocabulary

- **IMPLEMENTED:** repository code exists and has a local verification path.
- **EXTERNAL INTEGRATION:** depends on an independently configured third-party service and its current product/API terms.
- **MANUAL / EXPORT WORKFLOW:** Agent-Marketer prepares or analyzes work, while the user applies changes in the provider UI.
- **PLANNED:** not available as a supported product capability today.

See [Product Vision](vision.md) for the target operating framework and [Product Roadmap](product-roadmap.md) for the sequence to close the gaps.
