# CLI Reference

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

| Command | Purpose |
| :--- | :--- |
| `agent-marketer doctor` | Check Python, extras, `.env`, SQLite DB, skills, FFmpeg/Node/Remotion, and MCP server-name readiness |
| `agent-marketer --version` / `--format table` | Print runtime version or render `rich` tables instead of JSON |
| `agent-marketer ai health` | Check `AIEngine` providers, priority order, circuit-breaker state, and recent latency |
| `agent-marketer meta status \| probe \| insights \| sweep` | Read-only `TokenVault` status, live account probe, campaign insights, and portfolio fatigue sweep |
| `agent-marketer meta permissions \| publish-campaign \| publish-post \| batch-publish` | Check granted scopes and run guarded `PAUSED`-default campaign or organic publishing |
| `agent-marketer meta rules list \| create-schedule` / `meta watchdog` | Manage `adrules_library` dayparting rules and run account runway/CPA/frequency watchdog |
| `agent-marketer google status \| build` | Inspect `TokenVault` Google Ads accounts and compile `Paused`-default Editor CSVs |
| `agent-marketer video env [--with-remotion]` | Check `FFmpeg`, `Node.js`, bundled Arabic fonts, and shared Remotion runtime |
| `agent-marketer video check-shots \| validate-plan \| probe` | Validate `shots.csv`, `plan.json`/`plan.yaml` (workspace-contained), or media properties |
| `agent-marketer video remotion check \| init \| validate \| configure \| stills \| captions \| render` | Manage multi-tenant Remotion brand video projects (render is dry-run/approval-gated) |
| `agent-marketer audio synthesize \| master` | Synthesize VO via `VoiceProviderRouter` and run 3-layer audio mastering |
| `agent-marketer skills refs <slug>` / `inspect --compact` | Progressive-disclosure reference listing and compact metadata pack |
| `agent-marketer prospects query` / `reports render` | Query SQLite prospects or render QAHERA A4 HTML reports |
| `agent-marketer audit tail` / `summary` | Inspect redacted local runtime audit logs and lifecycle summary |
| `agent-marketer sync [--source <url-or-path>] [--dry-run]` | Safely update code/skills from GitHub or local repo without overwriting `data/` or `.env` |
| `uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload` | Start unified `FastAPI + HTMX` dashboard (`/ui`) |
| `python tools/seo_landing_audit.py --url https://example.com` | Run read-only SEO/Schema/TTFB preflight |
| `python tools/discover_prospects.py --limit=100 --out=data/discovery/batch.json` | Run 3-layer B2B discovery |
| `python tools/prospect_pipeline.py --seed-file <json> --verify` | Deduplicate into SQLite & verify HTTP |
| `python tools/merge_prospects_master.py --inputs a.csv b.csv` | Merge & deduplicate CSVs to CSV/XLSX |
| `python tools/export_crm.py --input <csv> --format all` | Export HubSpot, Zoho, Salesforce, Google CSVs |
| `python tools/safety_gate.py "<cmd>"` | Validate command against safety gate |
| `pytest -q tests/` | Run all 15 automated verification suites |
