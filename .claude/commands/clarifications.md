---
description: Build ONE batch of questions for the client (Excel) and the internal notes. Duplicates merged, only real client decisions asked.
argument-hint: <doc-folder>     e.g. toolshop-spec
---

Use the requirement-analyst agent in **consolidate** mode (Phase C in `.claude/agents/requirement-analyst.md`) on
`../toolshop-demo/requirements/$ARGUMENTS/`. It writes `analysis/clarifications-client.md` and `analysis/internal-notes.md`.

Then export the client sheet to Excel:
`.venv/bin/python tools/export_clarifications.py ../toolshop-demo/requirements/$ARGUMENTS/analysis/clarifications-client.md ../toolshop-demo/requirements/$ARGUMENTS/exports/clarifications-client.xlsx`

Finish with: gaps found, asked to the client (and how many are blockers), kept internal (by route), and the Excel path.
