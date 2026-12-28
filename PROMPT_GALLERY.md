# Prompt Gallery

> **Arabic Translation:** [PROMPT_GALLERY.ar.md](PROMPT_GALLERY.ar.md)

Copy-ready prompts. Each one is tied to a declarative pipeline in
`pipeline_defs/` and labeled with its tier: **`local_free`** runs with
no API keys, **`optional_api`** benefits from an LLM key,
**`external_provider`** needs a connected ad account. Prompts whose
pipeline is not built yet are labeled **Planned** — they describe the
roadmap, not a shipped capability.

## Available now (`local_free`)

### SEO & Landing Page Preflight — `seo-landing-preflight`

> Audit https://example.com for technical SEO before launch: title,
> meta, headings, structured data, and performance signals, then
> render the findings as a printable report.

### B2B Prospecting (Local Pipeline) — `b2b-prospecting-local`

> Show the prospects already staged in my local pipeline, filtered to
> verified companies, and export them as CRM-ready CSV files.

### Executive Dossier — `executive-dossier`

> Summarize recent workspace activity from the audit log and render
> it as an executive dossier I can print or share.

## Planned

These pipelines are on the roadmap; their prompts will move above
once each pipeline is proven end to end.

- **Market research** (`optional_api`) — Planned: "Research the
  competitors for this offer and summarize positioning gaps with
  sources."
- **Google Ads launch** (`external_provider`) — Planned: "Prepare a
  Google Ads campaign for this product and budget, created PAUSED
  for my approval."
- **Meta Ads audit** (`external_provider`) — Planned: "Audit my
  Meta Ads account read-only and report waste, fatigue, and
  tracking gaps."
- **Meta organic batch** (`external_provider`) — Planned: "Draft a
  week of organic posts for approval before anything is scheduled."
- **Reel production** (`local_free` / `optional_api`) — Planned:
  "Produce a short reel from this script and brand identity, with
  approval before the final render."
