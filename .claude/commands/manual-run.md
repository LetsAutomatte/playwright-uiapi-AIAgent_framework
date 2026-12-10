---
description: Run reviewed scenarios by hand (UI through Playwright MCP, API with real HTTP calls) and produce the manual test report.
argument-hint: <doc-folder> [ids | module=<name> | layer=ui|api | status=ready|pending]     e.g. my-spec module=checkout
---

The client project folder is the path written in `.claude/client-project.txt` (use it wherever `<client-project>` appears). Its layout is the standard in `docs/CLIENT_PROJECT_STRUCTURE.md`.

Arguments: `$ARGUMENTS` = the document folder, then an optional selection (scenario ids, or `module=`, `layer=`, `status=`). With no selection run all scenarios of the document.

Before starting:
1. Run `.venv/bin/python tools/check_scenarios.py <client-project>/scenarios/<doc-folder>`. Stop if it reports problems.
2. If any UI scenario is selected, check the Playwright MCP browser tools are available. If not, say so, run only the API ones and tell the person to reconnect `/mcp` (needs Node 20+).
3. Make the run folder `<client-project>/manual-runs/<doc-folder>/<YYYY-MM-DD>_run-<n>/` (n = next free number for that day).

Running:
- UI scenarios: ONE manual-runner agent call at a time (the browser is shared), grouped by module. Give it the project path, doc folder, scenario ids and the run folder.
- API scenarios: manual-runner agent calls may run in parallel, one per module.
- Never run a scenario the person excluded. PENDING scenarios are run too (result `Observed`), unless the selection says `status=ready`.

After the agents finish:
- `.venv/bin/python tools/manual_report.py <run-folder>` and fix any problem it lists (re-run that scenario if a result is wrong).
- Finish with the counts (Pass / Fail / Observed / Blocked) and the paths of `manual-test-report.xlsx` and `report.md`.
- List every Fail (possible defect) and tell the person the Observed items need their decision: they become the expected results, and the scenario turns READY.
- Do not start automation: the person reviews the report first.
