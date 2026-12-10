---
description: Write reviewable test scenarios (positive, negative, security, edge, boundary) for analysed stories, split into UI and API and grouped by module.
argument-hint: <doc-folder> <STORY-ID> [<STORY-ID> ...]     e.g. my-spec STORY-1 STORY-2
---

The client project folder is the path written in `.claude/client-project.txt` (use it wherever `<client-project>` appears). Its layout is the standard in `docs/CLIENT_PROJECT_STRUCTURE.md`.

Requirements live in `<client-project>/requirements/<doc-folder>/`. Arguments: `$ARGUMENTS` = the document folder,
then one or more story ids.

Scenarios are written under `<client-project>/scenarios/<doc-folder>/`, grouped by layer and then module:
- `ui/<module>/<STORY-ID>.md`
- `api/<module>/<STORY-ID>.md`
- `coverage/<STORY-ID>.md`
The module of each story comes from `<client-project>/requirements/<doc-folder>/modules.md` (table: Story | Module).
If the file or a story is missing there, propose modules from the story titles and `context.md` (lowercase, hyphens,
reuse a module name for stories of the same feature area, `cross-cutting` for the rest), show the table and wait for
the person to confirm before writing `modules.md`. Never guess silently.

Each story needs `analysis/<STORY-ID>/requirements.md` and `flows.md`. If one is missing, say so and skip that story:
the requirement analyst (`/analyze`) must run first.

Give each story its own block of scenario numbers so parallel runs never clash: find the highest S-number anywhere in
`<client-project>/scenarios/` and `<client-project>/tests/` (ids are unique in the whole project; a project with
none starts at S-001's block, so the first story gets S-101). Round that number up to the next hundred and add 1: the
first story starts there and each further story one hundred higher.

Use the test-case-writer agent, one call per story, in parallel. Give each one the story id, the folders, the module
and its first number.

Finish with a table: story, module, UI scenarios, API scenarios (READY / PENDING), smoke count, items not covered.
Then run the checker and fix every problem it lists (re-run the agent for that story if needed):
`.venv/bin/python tools/check_scenarios.py <client-project>/scenarios/<doc-folder>`
Then export the Excel test case sheet (the standard deliverable):
`.venv/bin/python tools/export_scenarios.py <client-project>/scenarios/<doc-folder>` and give its path.
Do not start automation: the person reviews and approves the scenarios first.
