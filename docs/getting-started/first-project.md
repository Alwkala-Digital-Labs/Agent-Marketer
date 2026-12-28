# First Project Walkthrough

<span class="status-badge status-implemented">IMPLEMENTED</span>

**Time: about 10 minutes. No ad accounts, no API keys.** This walkthrough
uses the included synthetic fixtures (`data/examples/`) so you can verify
every core workflow locally before connecting anything live. It assumes
the [light installation](installation.md) is done.

## 1. Launch the Local Dashboard

```bash
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```

Open `http://127.0.0.1:8000/ui`. On startup the app initializes its
SQLite tables automatically and loads categories from
`config/vertical_preset.yaml`.

**Expected:** the RTL dashboard workspace loads with prospect filters
(country, category, status) and module navigation. An empty prospect
list at this point is normal — nothing has been discovered yet.

> `AGENT_MARKETER_UI_TOKEN` only matters when exposing the dashboard
> beyond `127.0.0.1`. For this walkthrough you can leave it unset.

## 2. Run a Landing-Page SEO Preflight

```bash
python tools/seo_landing_audit.py --url https://example.com
```

**Expected:** a read-only JSON scorecard covering `<title>`,
`<meta description>`, `<h1>`, canonicals, `hreflang`, OpenGraph,
JSON-LD, and `TTFB`, with a pass/fail style result per check. This step
only reads the target page; it changes nothing.

## 3. Export Sample Prospects to CRM Formats

```bash
python tools/export_crm.py --input data/examples/sample_prospects.csv --format all
```

**Expected:** five CSV files under `data/crm_exports/` — HubSpot
(companies and contacts), Zoho, Salesforce, and Google Contacts. The output directory is
git-ignored, so sample exports never pollute the repository.

## Next steps

- Connect an agent host: [Codex](../integrations/codex.md) or
  [Claude Code](../integrations/claude-code.md) via MCP.
- See what is implemented versus external or planned:
  [Capability Matrix](../product/capabilities.md).
- Stuck on any step? Check [Troubleshooting](troubleshooting.md) before
  opening an issue.
