# Command: audit

Deterministically validate a shot list, prompt set, continuity compliance, and CHAI-grade quality.

## Dispatch Steps
1. Load `../memory/production-rules.md` and `../memory/style-playbooks.yaml` (if a playbook is active).
2. If a CSV shot-list is provided, run `python scripts/check_shots.py <csv_file>` via `run_command`.
3. Apply **CHAI Review Protocol** (Accurate, Complete, Constructive):
   - Every finding must cite an exact shot ID, line, or field (no vague criticism).
   - **Critical** (must fix): continuity breaks, duration < 0.6s or > tool max, impossible Arabic WPM (> 2.5–3 wps), AI text/logo inside generation prompts, or missing `proposed_fix`. Every critical finding MUST include a concrete `proposed_fix`.
   - **Suggestion**: playbook palette/camera drift or weak hook; include `proposed_change`.
   - **Nitpick**: minor polish.
   - Scan all shots for the same class of mistake before finishing.
4. Report findings and concrete fixes in **Arabic**.

## Do Not
- Do not skip running `scripts/check_shots.py` when a shot-list CSV is provided.
- Do not emit vague findings without a concrete `proposed_fix`.
