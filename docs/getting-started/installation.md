# Installation

<span class="status-badge status-implemented">IMPLEMENTED</span>

Pick the smallest path that matches your goal. You can add extras later;
nothing on this page requires ad-platform credentials.

| Path | For | Installs |
| :--- | :--- | :--- |
| **Light (recommended first)** | Runtime, CLI, local dashboard, synthetic examples | Core + `web` extra |
| **Full** | Crawling, browser discovery, document generation, MCP server | All extras |
| **Developer** | Contributing, tests, docs build | Full + `dev` extra |

## Prerequisites

- **Python 3.11+** (verified with Python 3.12 on Windows and 3.11 on Ubuntu CI).
- **Git** for cloning and version tracking.
- *(Optional, module-specific)* **`uv`** for the Google Ads MCP server,
  **Node.js** for the Remotion video toolchain, **`ffmpeg`** for audio
  mastering.

## Light path

```bash
git clone https://github.com/Alwkala-Digital-Labs/Agent-Marketer.git
cd Agent-Marketer
python -m venv .venv
```

Activate the virtual environment and install:

=== "Windows (PowerShell)"
    ```powershell
    .venv\Scripts\Activate.ps1
    pip install -e ".[web]"
    copy .env.example .env
    ```

=== "Linux / macOS"
    ```bash
    source .venv/bin/activate
    pip install -e ".[web]"
    cp .env.example .env
    ```

Then continue to [First Project](first-project.md). No API keys are
required for the synthetic walkthrough.

## Full path

```bash
pip install -e ".[all]"
```

This adds the `crawl`, `browser`, `reports`, and `mcp` extras on top of
the light path. Individual extras can also be installed on their own,
for example `pip install -e ".[web,mcp]"`.

`requirements.txt` remains as the legacy all-in-one list used by some
standalone scripts under `tools/` (prospecting and scout). Prefer the
package extras for new setups; install `requirements.txt` only if a
`tools/` script asks for a package that is not in an extra yet.

## Developer path

```bash
pip install -e ".[all,dev]"
pip install -r requirements-docs.txt
```

## Verify the installation

```bash
python -m pytest -q tests/
```

Expected result: **all tests pass**. The exact count grows with every
release, so it is intentionally not hardcoded here. If the audio suite
fails with an `ffmpeg` error, install `ffmpeg` or skip that suite — it
is not needed for the dashboard walkthrough. See
[Troubleshooting](troubleshooting.md) for common install-time failures.
