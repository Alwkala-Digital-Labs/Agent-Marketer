# Unified `FastAPI + HTMX` Dashboard

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

Starting in `v0.17.0` and expanded in `v0.18.0`, **Agent-Marketer** ships a unified RTL/LTR, Light/Dark-mode web workspace built on **FastAPI + HTMX** (`web/app.py`, `web/htmx_routes.py`, `web/htmx/`).

## Launch & Access Controls

```powershell
pip install -e ".[web]"
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```

- Dashboard URL: `http://127.0.0.1:8000/ui` (or `/`).
- **UI Token Guard:** Set `AGENT_MARKETER_UI_TOKEN` in `.env` whenever binding beyond `127.0.0.1`.
- **CSRF Protection:** State-changing HTMX actions require the `X-CSRF-Token` header (`UI_CSRF_TOKEN`).
- **Zero-Auto-Fetch (`run=1`):** Live ad-platform queries run only on explicit operator trigger, protecting API quotas.

## Modular HTMX Panels (13 Modules)

| Module (`web/htmx/`) | Route Prefix | Purpose |
| :--- | :--- | :--- |
| `overview.py` | `/ui/partials/overview` | 7-track OS strip, portfolio summary, SVG chart, and recent activity |
| `accounts.py` | `/ui/partials/vault` | Multi-platform `TokenVault` status, live probe telemetry, sync, and CSV export |
| `campaigns.py` | `/ui/partials/campaigns`, `/adsets`, `/ads` | Objective-aware Meta metrics, `ABO`/`CBO` badges, nested drill-down, sorting |
| `google_ads.py` | `/ui/partials/google/accounts`, `/campaigns`, `/keywords` | Read-only GAQL sync, enriched KPIs, search-term waste, negative-exact CSV |
| `google_builder.py` | `/ui/partials/google/csv` | Dual-Mode CSV Studio (`Easy Mode` AI + `Advanced Mode` editor) |
| `publishing.py` | `/ui/partials/publishing` | `PAUSED`-default Meta campaigns, organic publishing, batch scheduler, schedule rules |
| `video_studio.py` | `/ui/partials/video-studio` | `FFmpeg`/`Node.js`/Arabic fonts probe, `shots.csv` & `plan.json` validators |
| `studio.py` | `/ui/partials/studio` | Interactive production actions with unified `X-CSRF-Token` handling |
| `prospects.py` | `/ui/partials/prospects` | SQLite B2B prospect filtering, discovery jobs, and CRM CSV export |
| `seo.py` | `/ui/partials/seo` | Visual `TTFB`, `OpenGraph`, and `Schema.org` preflight card |
| `reports.py` | `/ui/partials/reports` | `QAHERA-PRINT-001` A4 HTML report browser |
| `settings.py` | `/ui/partials/system?tab=...` | Clean-architecture Settings Hub backed by `SettingsRegistry` & `SettingsService` |
| `common.py` | — | Shared `sort_rows()`, `col_preset_options()` (`all`/`perf`/`cost`), CSRF helpers |

## Settings Hub Tabs (`VALID_TABS`)

1. **`general`** — Branding (`APP_NAME`, `AGENCY_NAME`, `APP_LOGO_URL`), locale (`ar`/`en`), theme (`light`/`dark`), accent color, `OAUTH_BRIDGE_BASE_URL`.
2. **`ai`** *(legacy alias: `runtime`)* — `AIEngine` keys, failover order, live health probe, recent `ai_request_log` table.
3. **`integrations`** — `Serper`, `Tavily`, `Pipeboard Ads`, and `Adspirer Analytics` readiness & keys.
4. **`video`** — `DEFAULT_VIDEO_PROVIDER`, `DEFAULT_VOICE_PROVIDER`, `VOICE_PROVIDER_ORDER`, Veo/TTS models, `REMOTION_RUNTIME_ROOT`.
5. **`google`** — Google Ads OAuth 2.0, Developer Token, MCC ID, account sync, and Google Ads Editor link.
6. **`meta`** — Meta App ID/Secret, OAuth redirect URI, default Business ID, and permission check.
7. **`doctor`** — Read-only environment, extras, skills, and MCP server-name diagnostics.
