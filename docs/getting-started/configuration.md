# Configuration

<span class="status-badge status-implemented">IMPLEMENTED</span>

**You can skip this page until a module asks for a key.** The synthetic
[First Project](first-project.md) walkthrough needs no configuration at
all. Copy `.env.example` to `.env` when you start connecting providers,
and never commit `.env`.

## Required

Nothing is required for local evaluation. Every variable below is
optional and module-specific.

## Optional, per module

| Variable | Purpose | Default / Example |
| :--- | :--- | :--- |
| `AGENT_MARKETER_UI_TOKEN` | Dashboard guard when exposing `/ui` beyond localhost | unset |
| `AI_PROVIDER_ORDER` | AI provider failover priority for the Core AI Engine | provider default |
| `LLAMA_CPP_BASE_URL` | Local LLM inference endpoint | `http://localhost:8080` |
| `GEMINI_API_KEY` | Optional cloud AI provider | `""` |
| `OPENAI_API_KEY` | Optional cloud AI provider | `""` |
| `SERPER_API_KEY` / `TAVILY_API_KEY` | Optional search APIs | `""` |
| `GOOGLE_CLOUD_PROJECT` | GCP project ID for `google-ads-mcp` | `""` |
| `GOOGLE_ADS_LOGIN_CUSTOMER_ID` | Optional 10-digit MCC ID | `""` |
| `GOOGLE_ADS_MCP_TOOLS_CONFIG` | Namespace enable/disable YAML | `./tools/google_ads/tools_config.yaml` |
| `PIPEBOARD_API_TOKEN` | Optional CLI fallback for Pipeboard | Commented out by default |

## Vertical Preset (`config/vertical_preset.yaml`)

Customize target markets (`SA`, `AE`, `KW`, `OM`, `LY`, `QA`, `EG`, or
your own regions) and industry categories in
`config/vertical_preset.yaml`. The dashboard reads this file at startup.

## Security Rules

- Keep token-bearing MCP URLs exclusively inside local, untracked config
  (for example `~/.gemini/config/mcp_config.json` or `.env`).
- Run `git check-ignore <path>` before saving client files anywhere in
  the workspace.
- Ad-platform credentials belong in the encrypted TokenVault, not in
  plain files. See the security section of the documentation portal.
