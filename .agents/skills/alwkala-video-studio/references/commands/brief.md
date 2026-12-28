# Command: brief

Initialize a new AI video project using the Contextual Decision Layer (CDL).

## Dispatch Steps
1. Load `../../manifest.json` (`decision_gates` for `brief`) and `../memory/templates.yaml` (`creative_brief`).
2. Check if `.tidyfactor/video-brief.yaml` already exists on disk.
3. Compute `Unknowns = Required Decisions - Discovered Facts`.
4. For any remaining `Unknowns`, use `ask_question` with recommended defaults—never dump static text questionnaires.
5. Persist the confirmed brief to `.tidyfactor/video-brief.yaml` and present a concise **Arabic** summary.

## Do Not
- Do not ask for information the user already provided.
- Do not generate storyboards or prompts in this command; hand off to `design.md` once the brief is confirmed.
