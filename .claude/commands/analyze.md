---
description: Check a requirement: draw its flows, list the gaps, ask questions. Run again after answering to get the requirements document.
argument-hint: <doc-folder> <STORY-ID> [<STORY-ID> ...]     e.g. toolshop-spec REQ-01 REQ-02
---

Requirements live in the demo client project: `../toolshop-demo/requirements/`.
Arguments: `$ARGUMENTS` = the document folder name, then one or more story ids.

Import first, if the folder has no `stories/` yet. The person gives the source file path with `--from <file>`:
- Word (.docx): `.venv/bin/python tools/import_requirements.py --from <file> --out ../toolshop-demo/requirements/<doc-folder>`
- Excel and Jira importers are not built yet: say so and stop.

For each story id, use the requirement-analyst agent (one agent call per story, run them in parallel) on
`../toolshop-demo/requirements/<doc-folder>/stories/<ID>.md`. Tell it to follow the current instructions in
`.claude/agents/requirement-analyst.md`.

After the agents finish, render the drawings to images:
`.venv/bin/python tools/render_flows.py ../toolshop-demo/requirements/<doc-folder>/analysis`

Finish with a short table: story id, number of gaps, number of diagrams, and the paths of the images.
If a diagram failed to render, fix its syntax (see the agent file) and render again.
