# Repository Structure

<span class="status-badge status-implemented">IMPLEMENTED v0.18.0</span>

```text
Agent-Marketer/
├── mkdocs.yml                         # MkDocs Material bilingual site config
├── docs/                              # Bilingual EN/AR documentation source
├── config/
│   ├── vertical_preset.yaml           # Configurable countries & B2B categories
│   ├── meta_inbox_automation_pack.yaml # Multi-vertical Meta Inbox automation pack
│   └── video_playbooks.yaml           # Reels safe zones, typography & video playbooks
├── src/agent_marketer/
│   ├── ai/                            # AIEngine, ProviderRouter, AgentLoop & types
│   ├── core/                          # SettingsRegistry, SettingsService, Skills, Safety, Doctor
│   ├── integrations/                  # TokenVault, MetaGraphClient, GoogleAdsClient & OAuth routes
│   ├── modules/                       # video_studio, audio_studio, av_providers, meta_publisher, google_ads_builder
│   └── adapters/                      # http_sidecar.py (OpenAPI 3.1) & mcp_server.py
├── templates/
│   └── remotion-brand-video-boilerplate/ # Reusable Remotion Reels motion library & validator
├── toolchains/
│   └── remotion/                      # Shared Remotion Node.js runtime & package-lock.json
├── .agents/
│   ├── plugins/marketer/              # Plugin manifest, hooks & subagent roles
│   └── skills/                        # 13 domain skills (ads, organic, SEO, research, prospecting, video)
├── tools/
│   ├── google_ads/                    # gaql_library.yaml, tools_config.yaml, QAHERA template
│   ├── oauth_bridge/                  # Zero-storage PHP OAuth callback relay
│   ├── doc-craft/                     # Multi-format PDF/HTML/DOCX/PPTX synthesis
│   └── scout/                         # Social channel & SMTP email verification
├── web/
│   ├── app.py                         # FastAPI + Uvicorn entrypoint (/ and /ui)
│   ├── htmx_routes.py                 # HTMX router aggregator
│   └── htmx/                          # 13 modular UI panels
├── tests/                             # 15 automated pytest suites
└── data/examples/                     # Synthetic fixtures (runtime data git-ignored)
```
