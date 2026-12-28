# Agent-Marketer — Host Entry Point

This file is a thin pointer. The single source of truth for agent
directives in this workspace is [AGENTS.md](AGENTS.md), with the full
guide in [agent.md](agent.md) (Arabic: [agent.ar.md](agent.ar.md)).

Read AGENTS.md before acting. In particular:

- Ad objects are created `PAUSED` by default; activation requires
  explicit, recorded human approval.
- External writes go through preview and approval first.
- Never print, log, or commit secrets or tokens.
- Capability labels are honest: implemented, external integration,
  manual workflow, and planned are never blurred.
- Declarative pipelines live in `pipeline_defs/`; every handler
  binds to a real `MarketingRuntime` method (enforced by tests).
