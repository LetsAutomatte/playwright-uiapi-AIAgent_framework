# Client project structure (standard for ALL clients)

Every client project, whatever the application, uses this layout. Agents and `qa-kit init` follow it; they never
invent another one. Only create a folder when it has content.

```
<client-project>/
├── CLAUDE.md                          rules for agents working in this project
├── requirements/<doc>/                one folder per requirement document (Word, Excel, Jira export, text)
│   ├── source/                        the original file, never edited
│   ├── stories/<ID>.md                one file per story (REQ-01, CX-04, ...)
│   ├── context.md                     shared background of the document
│   ├── modules.md                     table: story -> module
│   ├── analysis/<ID>/                 flows.md, flows/*.png, questions.md, requirements.md
│   ├── analysis/clarifications-client.md, internal-notes.md
│   └── exports/                       Excel sheets sent to / returned by the client
├── scenarios/<doc>/
│   ├── ui/<module>/<ID>.md            UI scenarios (reviewable, not code)
│   ├── api/<module>/<ID>.md           API scenarios
│   ├── coverage/<ID>.md               coverage table, summary, review questions
│   └── exports/test-cases.xlsx        THE test case sheet (generated; sheets: Test cases, Coverage, Summary)
├── manual-runs/<doc>/<date>_run-<n>/  results/S-nnn.json, evidence/*.png, manual-test-report.xlsx, report.md
├── tests/
│   ├── ui/<module>/test_<feature>.py  automated UI tests
│   └── api/<module>/test_<feature>.py automated API tests
├── pages/<module>/<page>_page.py      page objects (<Page>Page)
├── api/<module>/<resource>_api.py     API clients (<Resource>Api)
├── data/                              test data (YAML/JSON), data/<env>/ overrides
├── conftest.py  pytest.ini  .env  .env.example
└── runs/  logs/  reports/             generated, git-ignored
```

## Rules
1. **Layer first, then module.** `ui` = what a person does and sees in the browser. `api` = the API itself (status
   codes, responses, tokens, access rules), no browser. A scenario is in exactly one layer. If it only uses the API to
   prepare data or read a value, it is still `ui`. If a rule matters in both layers, write one scenario in each.
2. **Module = a feature area** (`authentication`, `product-catalog`, `checkout`, `access-control` ...), lowercase with
   hyphens, taken from `requirements/<doc>/modules.md`. Several stories can share a module. The same module name is
   used in `scenarios/ui`, `scenarios/api`, `tests/ui`, `tests/api`, `pages` and `api`.
3. **One scenario id (S-nnn) is unique in the whole project.** A scenario in `scenarios/<layer>/<module>/` becomes the
   test `tests/<layer>/<module>/test_<feature>.py::test_s<nnn>_<short_name>`, with the same tags.
4. **Tags:** `smoke`, `regression` (smoke is a subset of regression). Pending scenarios (expected result not
   confirmed) are not automated until confirmed.
5. **Cross-cutting items** (not tied to one feature) use the module `cross-cutting`.
6. **pytest:** the same file name can appear in `tests/ui/<module>/` and `tests/api/<module>/`, so set
   `--import-mode=importlib` in `pytest.ini` (or give every test file a unique name).
7. **Never** edit `source/`, and never put secrets anywhere except `.env`.

## Scenario standard (what `tools/check_scenarios.py` enforces)
- Heading `### S-nnn <title>`; then the line `Type: <Positive|Negative|Boundary|Edge|Security> | Level: <UI|API> | Tag: <smoke, regression|regression> | Priority: <P1|P2> | Status: <READY|PENDING>`.
- Required lines: `Source:` (AC, Q-nn, flow or internal note), `Steps:` (max 8), `Expected:`. A PENDING scenario also has `Pending because:`.
- Groups inside a file, in this order: Positive, Negative, Boundary, Edge cases, Security. No other `##` headings.
- Each layer file starts with `Status: DRAFT` or `APPROVED`. Only a person changes DRAFT to APPROVED. Nothing is automated before that.
- Numbers: S-nnn, one block of one hundred per story per run, never reused.
- Check a folder: `python tools/check_scenarios.py <client-project>/scenarios/<doc>`

## Test case sheet (standard deliverable for every client)
- The agent writes the structured scenario files; `python tools/export_scenarios.py <client-project>/scenarios/<doc>` turns them into `exports/test-cases.xlsx`. Re-run it after any change; never edit the xlsx by hand except the columns `Review` (Approved / Rejected / Needs change) and `Reviewer comment`.
- One row per scenario: ID, Layer, Module, Story, Type, Title, Priority, Tag, Status, Source, Preconditions, Data, Steps, Expected, Pending because, Review, Reviewer comment, Automation.
- Order of work: scenarios written -> checked (`check_scenarios.py`) -> Excel exported -> person reviews -> automation of the READY and approved rows.

## Manual run (step between scenarios and automation)
- Order: scenarios reviewed -> manual run (`/manual-run`) -> manual test report -> decisions -> automation.
- UI scenarios are run in a real browser through Playwright MCP; API scenarios with real HTTP calls. The runner writes one `results/S-nnn.json` per scenario.
- Result values: `Pass`, `Fail` (possible defect), `Observed` (scenario was PENDING: what the app did is a proposed expected result), `Blocked`, `Not run`.
- `python tools/manual_report.py <run-folder>` builds `manual-test-report.xlsx` (Summary, Results, Failures and observations) and `report.md`. Columns `Defect id` and `Decision` are for the person.
- Automation only takes scenarios that passed manually, or Observed ones the person confirmed. It reuses the locators recorded in the run.
