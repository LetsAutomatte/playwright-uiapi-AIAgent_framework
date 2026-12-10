---
description: Check a requirement: draw its flows, list the gaps, ask questions. Run again after answering to get the requirements document.
argument-hint: <doc-folder> <STORY-ID> [<STORY-ID> ...]     e.g. my-spec STORY-1 STORY-2
---

The client project folder is the path written in `.claude/client-project.txt` (use it wherever `<client-project>` appears). Its layout is the standard in `docs/CLIENT_PROJECT_STRUCTURE.md`.

Requirements live in the client project: `<client-project>/requirements/`.
Arguments: `$ARGUMENTS` = the document folder name, then one or more story ids.

Import first, if the folder has no `stories/` yet. The person gives the source file path with `--from <file>`:
- Word (.docx): `.venv/bin/python tools/import_requirements.py --from <file> --out <client-project>/requirements/<doc-folder>`
- Excel and Jira importers are not built yet: say so and stop.

For each story id, use the requirement-analyst agent (one agent call per story, run them in parallel) on
`<client-project>/requirements/<doc-folder>/stories/<ID>.md`. Tell it to follow the current instructions in
`.claude/agents/requirement-analyst.md`.

After the agents finish, render the drawings to images:
`.venv/bin/python tools/render_flows.py <client-project>/requirements/<doc-folder>/analysis`

Finish with a short table: story id, number of gaps, number of diagrams, and the paths of the images.
If a diagram failed to render, fix its syntax (see the agent file) and render again.
