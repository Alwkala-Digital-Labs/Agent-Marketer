# Tools & Runtime Modules Reference

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

## Embeddable Runtime (`src/agent_marketer/`)
- **`ai/`**: `types.py`, `providers.py`, `router.py`, `agent_loop.py` (`AIEngine` mounted on `MarketingRuntime.ai`).
- **`core/`**: `settings_registry.py`, `settings_service.py`, `skills.py`, `safety.py`, `audit.py`, `doctor.py`, `sync.py`, `context.py`.
- **`integrations/`**: `meta_token_vault.py` (`TokenVault`), `meta_client.py`, `meta_credentials.py`, `meta_oauth_routes.py`, `google_ads_client.py`, `google_oauth_routes.py`, `env_loader.py`.
- **`modules/`**: `video_studio.py`, `audio_studio.py`, `av_providers.py`, `meta_publisher.py`, `google_ads_builder.py`, `prospecting.py`, `reports.py`, `seo_audit.py`.
- **`adapters/`**: `http_sidecar.py` (OpenAPI 3.1 + `/v1/video/remotion/*`), `mcp_server.py` (`stdio` + `video_remotion_*`).

## Web Dashboard (`web/`)
- `web/app.py`: FastAPI + Uvicorn entrypoint (`/` and `/ui`).
- `web/htmx_routes.py` & `web/htmx/` (**13 modules**): `overview.py`, `accounts.py`, `campaigns.py`, `google_ads.py`, `google_builder.py`, `publishing.py`, `video_studio.py`, `studio.py`, `prospects.py`, `seo.py`, `reports.py`, `settings.py`, `common.py`.

## Templates, Toolchains & Config
- `templates/remotion-brand-video-boilerplate/`: `src/motion/` library, `BrandVideo.tsx`, `Root.tsx`, `scripts/create_project.py`, `scripts/validate_project.py`.
- `toolchains/remotion/`: Shared Node.js Remotion runtime (`package.json`, `package-lock.json`).
- `config/`: `vertical_preset.yaml`, `meta_inbox_automation_pack.yaml`, `video_playbooks.yaml`.

## Standalone CLI Tools (`tools/`)
- `tools/oauth_bridge/callback.php`: Zero-storage PHP OAuth callback relay.
- `tools/seo_landing_audit.py`: HTML parser & JSON-LD / OpenGraph / TTFB auditor.
- `tools/safety_gate.py`: Shell command & secret-staging blocker.
- `tools/prospect_pipeline.py`, `tools/discover_prospects.py`, `tools/merge_discovery.py`, `tools/merge_prospects_master.py`, `tools/export_crm.py`.
- `tools/scout/`: `run_scout.py`, `batch_scout.py`, and platform scrapers.
- `tools/doc-craft/`: Multi-format PDF/HTML/DOCX/PPTX synthesis.
- `tools/google_ads/`: `gaql_library.yaml`, `tools_config.yaml`, `qahera_report_template.html`.
