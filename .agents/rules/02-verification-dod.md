# Rule 02: Verification Gate & Definition of Done (DoD)

No agent may mark an audit, campaign build, pipeline run, or code edit complete without running and reporting the matching verification check (`exit code 0`):

| Action Type | Mandatory Verification Gate | Command / Check |
| :--- | :--- | :--- |
| **Landing Page / SEO Preflight** | HTML metadata, canonical & JSON-LD syntax check | `python tools/seo_landing_audit.py --url/--file ...` |
| **Google Ads Editor CSV Export** | Character-cap & bid-policy validator | Verify Headlines `<= 30`, Descriptions `<= 90`, `PAUSED`, `EU political ads = No` |
| **Code / WebUI / Pipeline Edit** | Unit & hygiene test suite | `pytest -q tests/` and `python -m compileall -q web tools` |
| **MCP Write (`google-ads-mcp` / `pipeboard`)** | Two-step Propose -> Confirm checksum / explicit approval | `validate_only=True` diff or `PAUSED` draft confirmation |
| **MkDocs / Bilingual Docs Edit** | Strict build & broken-link check | `mkdocs build --strict` |
| **DDCMS / PHP Portal Edit** | Syntax lint, article JSON & sitemap XML check | `php engine/verify_portal.php` (or `php -l` + `ArticleRepository`) |
| **Git Staging / Push** | Secret, broken link & IP hygiene verification | `git check-ignore` on local artifacts + CI checks |
| **Declarative Pipeline / Schema Edit** | Real-handler binding & containment test | `python -m pytest -q tests/test_pipelines.py tests/test_docs_guards.py` |

### Release Sequencing & Contract Invariants

- **No version skipping:** Advance releases strictly one step at a time (`0.18.1 → 0.19.0 → 0.20.0 → …`). Ship each phase under its own version before starting the next; do not jump prematurely to `v1.0.0` (continue the `0.2x` series until stability criteria are proven).
- **Real handlers only:** Verify every `handler` name in plans and `pipeline_defs/*.yaml` resolves to an actual callable on `MarketingRuntime` before committing.
- **Docs guards:** Never hardcode test counts (`\d+ passed`) in `README` or `docs/`; keep Arabic mirrors for every `docs/getting-started/*.md` page and keep `VERSION`, `__init__.py`, `MarketingRuntime.VERSION`, and `seo_audit.py` UA synchronized.
- **Cross-platform path safety:** Validate workspace containment with `PurePosixPath` and `PureWindowsPath` alongside `Path` so POSIX absolute paths and `..` traversal are rejected on both Windows and Linux.

> **Windows PowerShell Note:** When running inline `php -r` or `python -c`, avoid `\"` escaping inside single-quoted strings; use string concatenation or a repository script instead.
