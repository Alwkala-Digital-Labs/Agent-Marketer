# Platform Overview

<span class="status-badge status-implemented">IMPLEMENTED</span>

Agent-Marketer is an open-source operating framework and local runtime
that equips coding agents with specialized marketing skills, tools,
integrations, and operational safeguards. A host agent (Codex, Claude
Code, or another MCP client) discovers marketing workflows and calls
local capabilities through MCP, CLI, Python SDK, or HTTP/OpenAPI, with
human approval before consequential external changes.

New here? Start with [Installation](installation.md), then the
[First Project](first-project.md) walkthrough — no API keys needed.

## Core Modules

| Layer | Purpose | Key Files | Status |
| :--- | :--- | :--- | :--- |
| **Runtime & Host Interfaces** | `MarketingRuntime`, CLI, MCP server, HTTP/OpenAPI sidecar | `src/agent_marketer/`, `pyproject.toml` | `IMPLEMENTED` |
| **Core AI Engine** | Provider-agnostic Gemini / OpenAI / LlamaCpp routing with failover | `src/agent_marketer/ai/` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **Agent Skills & Routing** | 13 marketing/video skills, registry, safety gates | `.agents/skills/`, `agent.md` | `IMPLEMENTED` |
| **Local Dashboard** | RTL FastAPI + HTMX workspace, Settings Hub | `web/app.py`, `web/htmx/` | `IMPLEMENTED` |
| **TokenVault & OAuth** | Fernet-encrypted Meta/Google credentials, OAuth routes | `src/agent_marketer/integrations/` | `IMPLEMENTED` |
| **Paid Ads** | Google Ads GAQL + Editor CSV Studio, Meta publishing/rules/watchdog | `tools/google_ads/`, `src/agent_marketer/modules/` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **SEO & Copy Skills** | Landing preflight, JSON-LD, direct-response copy | `tools/seo_landing_audit.py`, `.agents/skills/tidyfactor-seo/` | `IMPLEMENTED` |
| **B2B Prospect Pipeline** | Discovery, SQLite deduplication, verification, CRM CSV export | `tools/prospect_pipeline.py`, `tools/scout/` | `IMPLEMENTED` |
| **Video & Audio Studio** | Remotion brand-video bridge, voice routing, audio mastering | `templates/remotion-brand-video-boilerplate/`, `toolchains/remotion/` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **Executive Reporting** | `QAHERA-PRINT-001` A4 HTML, PDF, DOCX, PPTX | `tools/google_ads/qahera_report_template.html`, `tools/doc-craft/` | `IMPLEMENTED` |

For the authoritative maturity of every capability — native code versus
external provider versus manual workflow versus planned — see the
[Capability Matrix](../product/capabilities.md).
