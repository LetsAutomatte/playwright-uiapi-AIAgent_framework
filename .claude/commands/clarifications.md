---
description: Build ONE batch of questions for the client (Excel) and the internal notes. Duplicates merged, only real client decisions asked.
argument-hint: <doc-folder>     e.g. my-spec
---

The client project folder is the path written in `.claude/client-project.txt` (use it wherever `<client-project>` appears). Its layout is the standard in `docs/CLIENT_PROJECT_STRUCTURE.md`.

Use the requirement-analyst agent in **consolidate** mode (Phase C in `.claude/agents/requirement-analyst.md`) on
`<client-project>/requirements/$ARGUMENTS/`. It writes `analysis/clarifications-client.md` and `analysis/internal-notes.md`.

Then export the client sheet to Excel:
`.venv/bin/python tools/export_clarifications.py <client-project>/requirements/$ARGUMENTS/analysis/clarifications-client.md <client-project>/requirements/$ARGUMENTS/exports/clarifications-client.xlsx`

Finish with: gaps found, asked to the client (and how many are blockers), kept internal (by route), and the Excel path.
