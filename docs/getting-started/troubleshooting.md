# Troubleshooting

<span class="status-badge status-implemented">IMPLEMENTED</span>

## Installation and first run

| Issue | Root Cause | Resolution |
| :--- | :--- | :--- |
| **Install takes very long or fails on browser packages** | `requirements.txt` pulls Playwright/Camoufox and the full crawl stack | Use the light path `pip install -e ".[web]"` from [Installation](installation.md); add extras later |
| **`python` is 3.10 or older** | The runtime requires Python 3.11+ | Install Python 3.11+, delete `.venv`, and recreate it |
| **PowerShell refuses `Activate.ps1`** | Script execution policy | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then activate again |
| **Port 8000 already in use** | Another local server is bound to it | Start uvicorn with `--port 8001` and open that port instead |
| **Dashboard asks for a token** | `AGENT_MARKETER_UI_TOKEN` is set in `.env` | Enter that value, or unset it for localhost-only use |
| **Audio tests fail mentioning `ffmpeg`** | `ffmpeg` is not installed | Install `ffmpeg`, or skip that suite — it is not needed for the dashboard |
| **A `tools/` script reports a missing package** | Standalone scripts may need legacy dependencies | Install `requirements.txt`, or the matching package extra if one exists |

## Providers and integrations

| Issue | Root Cause | Resolution |
| :--- | :--- | :--- |
| **`google-ads-mcp` `403: access_denied` on OAuth** | GCP OAuth app is in *Testing* mode without your email listed | Add your Google Ads login email under **Test users** in Google Cloud Console |
| **Google Ads API Developer Token Test-Account Error** | GCP project lacks active Cloud Billing for Explorer Access | Use `pipeboard-ads` (`ads.mcp.pipeboard.co`) or `adspirer-analytics` for live accounts |
| **Port `8080` collision** | `llama-cpp` uses port `8080` by default | Set `PORT=8090` if running `google-ads-mcp` in HTTP OAuth Proxy mode |
| **Adspirer quota `15/15` exhausted** | Monthly Free-tier call limit reached | Route read+write queries to `pipeboard-ads` (`30`/week Free) or local GAQL |
| **Hook path error in Antigravity plugin** | Plugin CWD executes inside `.agents/plugins/marketer/` | Ensure `.agents/plugins/marketer/tools/safety_gate.py` exists alongside `hooks.json` |

Still stuck? Open a [GitHub Discussion](https://github.com/Alwkala-Digital-Labs/Agent-Marketer/discussions)
with your OS, Python version, install path (light/full/developer), and
the exact command that failed — never paste tokens or `.env` values.
