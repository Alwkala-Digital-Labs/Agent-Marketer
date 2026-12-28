# Configuration Reference

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

Configuration keys are centrally declared in `src/agent_marketer/core/settings_registry.py` and editable via `.env` or the encrypted Settings Hub (`/ui/partials/system?tab=<group>`).

## Core Security & Runtime Keys
- `TOKEN_ENCRYPTION_KEY` *(or `META_VAULT_KEY`)*: Fernet key encrypting SQLite `TokenVault` secrets.
- `AGENT_MARKETER_UI_TOKEN`: Bearer/UI guard when exposing `/ui` beyond `127.0.0.1`.
- `PUBLIC_MEDIA_BASE_URL`: Optional HTTPS bridge for Instagram API media publishing.
- `APP_ENV`, `DATA_DIR`, `GOOGLE_CLOUD_PROJECT`, `GOOGLE_ADS_MCP_TOOLS_CONFIG`, `PORT` (`8090`), `GOOGLE_ADS_MCP_BASE_URL`.

## Settings Hub Groups (`SETTING_GROUPS`)

| Tab ID | Keys |
| :--- | :--- |
| **`general`** | `APP_NAME`, `AGENCY_NAME`, `APP_LOGO_URL`, `APP_LOCALE`, `APP_THEME`, `APP_ACCENT_COLOR`, `OAUTH_BRIDGE_BASE_URL` |
| **`ai`** *(alias: `runtime`)* | `AI_PROVIDER_ORDER`, `GEMINI_API_KEY`, `AI_GEMINI_MODEL`, `OPENAI_API_KEY`, `AI_OPENAI_MODEL`, `LLAMA_CPP_BASE_URL`, `LLAMA_CPP_MODEL` |
| **`integrations`** | `SERPER_API_KEY`, `TAVILY_API_KEY`, `PIPEBOARD_API_TOKEN`, `ADSPIRER_API_KEY` |
| **`video`** | `DEFAULT_VIDEO_PROVIDER`, `DEFAULT_VOICE_PROVIDER`, `VOICE_PROVIDER_ORDER`, `GEMINI_VEO_MODEL`, `GEMINI_TTS_MODEL`, `OPENAI_TTS_MODEL`, `REMOTION_RUNTIME_ROOT`, `GOOGLE_FLOW_ENDPOINT`, `CUSTOM_VIDEO_ENDPOINT`, `CUSTOM_VIDEO_API_KEY` |
| **`google`** | `GOOGLE_ADS_DEVELOPER_TOKEN`, `GOOGLE_ADS_LOGIN_CUSTOMER_ID`, `GOOGLE_ADS_CLIENT_ID`, `GOOGLE_ADS_CLIENT_SECRET`, `GOOGLE_ADS_REDIRECT_URI`, `GOOGLE_ADS_REFRESH_TOKEN`, `GOOGLE_ADS_ACCESS_TOKEN` |
| **`meta`** | `META_APP_ID`, `META_APP_SECRET`, `META_REDIRECT_URI`, `META_DEFAULT_BUSINESS_ID` |
| **`doctor`** | Read-only diagnostics (Python, extras, skills, FFmpeg/Node/Remotion, MCP server names) |

## Repository Config Files (`config/`)
- `config/vertical_preset.yaml`: `countries` and `categories` for B2B discovery.
- `config/meta_inbox_automation_pack.yaml`: Multi-vertical Meta Inbox automation templates.
- `config/video_playbooks.yaml`: Reels safe zones (`270 / 672 / 65`), typography floors, and presets.
- `tools/google_ads/tools_config.yaml`: Enables/disables `customers`, `search`, `metadata`, `labels`, `assets`.
