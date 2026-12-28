# Testing, Linting & CI Verification

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

## Automated Test Suites (`pytest -q tests/` — 15 Files)

| Suite | Coverage |
| :--- | :--- |
| `tests/test_core.py` | `web/app.py`, CSV merge/dedup, CRM export, Google Ads templates, SEO audit |
| `tests/test_safety_gate.py` | Destructive command blocking, inline secret redaction, SSRF protection |
| `tests/test_runtime.py` | `MarketingRuntime`, `SkillsRegistry`, `AuditLogger`, `safe_sync_workspace`, HTTP/MCP, `doctor`/`onboard` |
| `tests/test_ai_engine.py` | `AIEngine`, `ProviderRouter` failover, `ai_request_log`, `AgentLoop` |
| `tests/test_settings_service.py` | `SettingsRegistry`, `SettingsService`, tab normalization (`general`..`video`..`doctor`) |
| `tests/test_meta_token_vault.py` | Fernet encryption, `TokenVault` storage, probe capability |
| `tests/test_meta_client.py` | Graph API `v21.0` queries, objective-aware metrics, portfolio sync |
| `tests/test_meta_publisher.py` | `PAUSED`-default campaign creation, organic publishing, guardrails |
| `tests/test_enhanced_automation.py` | Automated rules, batch scheduling, `Watchdog` health checks |
| `tests/test_google_ads_client.py` | GAQL presets, enriched metrics, OAuth resolution |
| `tests/test_google_ads_builder.py` | Dual-mode CSV Studio, `Policy Self-Repair`, Editor CSV export |
| `tests/test_web_htmx.py` | Unified `FastAPI + HTMX` routes, sorting, presets, all settings tabs |
| `tests/test_ui_publishing.py` | `/ui/partials/publishing` & rule scheduling endpoints |
| `tests/test_av_studio.py` | `AudioStudioService`, `VideoStudioService`, provider routers |
| `tests/test_video_studio_integration.py` | End-to-end Remotion bridge, workspace containment, validation |

## Linting & CI/CD Gates (`.github/workflows/ci-security.yml` & `docs.yml`)

- **Linting:** `ruff check src tests` and `python -m compileall -q src tests web tools`.
- **Hygiene & Governance:** Scans tracked text files (skipping binary fonts `.ttf`, `.otf`, `.woff`, `.woff2`) for secrets, broken relative Markdown links, `file:///` links, unexpected public IPv4 literals, JSON/YAML validity, and `VERSION` synchronization.
- **Strict Documentation:** Runs `python -m mkdocs build --strict` in both `ci-security.yml` and `docs.yml`.
