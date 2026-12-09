# QA Automation Starter Kit: Folder Structure

Dec 8, 2026 · @Shruti

The kit lives in three separate places: two private Python packages and one generated folder per client project.

## Three repositories

Each piece is its own git repository; only the client project, plus the runtime package it depends on, ever goes to a client.

| Repository | What it is | Installed as | Goes to the client |
| --- | --- | --- | --- |
| `playwright-uiapi-core` | pytest plugin with the shared framework | Wheel, `pip install playwright_uiapi_core-<version>-py3-none-any.whl` | Yes, as a dependency |
| `qa-kit` | Private tool: CLI, web UI, agents, connectors | Wheel, gives the `qa-kit` command | Never |
| `<client-project>` | One folder per client, created by `qa-kit init <name>` | A normal pytest project | Yes, on handover |

Both packages stay private: built as `.whl` files with `python -m build`, kept in a private GitHub repository, and installed from the file or with `pip install git+<private repo URL>`.

## playwright-uiapi-core (pytest plugin)

Installing the package registers it with pytest automatically, so every client project gets the fixtures, markers, logging and results file without extra code.

```
playwright-uiapi-core/
├── pyproject.toml              package metadata; registers the pytest plugin
├── README.md
├── src/playwright_uiapi_core/
│   ├── __init__.py
│   ├── plugin.py               pytest entry point: options, markers, hooks
│   ├── config.py               reads project.json and .env per environment
│   ├── browser.py              browser, context and page fixtures
│   ├── auth.py                 log in once per role, reuse saved sessions
│   ├── api.py                  base API client on Playwright's request context
│   ├── data.py                 test data loading and cleanup
│   ├── base_page.py            BasePage for page objects
│   ├── health.py               environment health check before a run
│   ├── results.py              writes results.json and summary.json per run
│   └── log_setup.py            JSON log lines with timestamps, secrets masked
└── tests/                      tests for the runtime itself
```

| File | Why it matters |
| --- | --- |
| `pyproject.toml` | The `pytest11` entry point makes pytest load `plugin.py` in any project that installs the package |
| `plugin.py` | Adds `--env`, registers the `smoke` and `regression` markers, runs the health check, writes results |
| `auth.py` | Saves Playwright storage state per role so tests skip the login screen |
| `results.py` | The files the dashboard, triage rules and re-run of failed tests read |

## qa-kit (private tool)

The tool holds everything that creates and manages tests, and the templates it copies into each new client project.

```
qa-kit/
├── pyproject.toml              package metadata; installs the qa-kit command
├── README.md
├── src/qa_kit/
│   ├── cli.py                  qa-kit init | start | doctor | update | export
│   ├── server/                 FastAPI app and routes for the UI
│   ├── ui/                     HTML, CSS and JavaScript pages
│   ├── pipeline/               runs Claude Code headless, saves progress, resumes
│   ├── sources/                jira, excel, word, text, openapi, postman readers
│   ├── exporters/              excel, csv, word, pdf, test management import files
│   ├── connectors/             jira (v1); xray, testrail, azure devops (later)
│   ├── triage/                 rule-based failure labels, no AI
│   ├── dashboard/              reads run summaries for trends
│   ├── housekeeping/           30-day cleanup, export run as zip
│   └── templates/              copied into new projects by qa-kit init
│       ├── CLAUDE.md
│       ├── claude/agents/      the 7 agent files
│       ├── claude/commands/    start, automate, run, report
│       ├── mcp.json            Playwright MCP configuration
│       ├── pytest.ini
│       └── ci/                 GitHub Actions, GitLab, Jenkins, Azure Pipelines
├── demo/                       demo app requirements and expected cases
└── tests/                      tests for the tool itself
```

| Folder | Why it matters |
| --- | --- |
| `templates/claude/agents/` | The single master copy of the agents; `qa-kit update` refreshes it in every project |
| `pipeline/` | Starts each step with `claude -p`, records AI usage in the agent log, resumes after a usage limit |
| `triage/` | Labels failures by rules before any AI is asked |
| `demo/` | The fixed project used for the agent quality check |

## Client project

`qa-kit init acme-checkout` creates this folder as its own git repository; tests run in it with plain `pytest`.

```
acme-checkout/
├── pyproject.toml              depends on playwright-uiapi-core
├── pytest.ini                  markers smoke and regression, default options
├── conftest.py                 project-specific fixtures
├── project.json                saved project answers
├── .env                        secrets (never committed)
├── .env.example                the same keys with empty values
├── .gitignore
├── CLAUDE.md                   rules: coding style, healer limits
├── .claude/
│   ├── agents/                 the 7 agent files
│   └── commands/               start, automate, run, report
├── .mcp.json                   Playwright MCP configuration
├── requirements/
│   ├── ACME-221.md             understood requirement and clarifications
│   └── docs/                   requirements workflow documents and sign-offs
├── scenarios/
│   └── ACME-221.yaml           scenarios, markers, requirement links
├── pages/
│   └── checkout_page.py        page objects
├── api/
│   └── orders_api.py           API clients
├── tests/
│   ├── ui/test_checkout.py
│   └── api/test_orders.py
├── test_data/
│   ├── staging.json
│   └── uat.json
├── runs/
│   └── 2026-12-08_1705_run-23/ results.json, summary.json, report.html, traces/
├── logs/
│   └── 2026-12-08/             run, agent, approval, integration and app logs
├── memory/
│   ├── traceability.json       requirement to scenario to test to tool ID
│   ├── tcm-map.json            scenario to test management ID
│   └── bug-links.json          test to Jira bug
├── exports/                    Excel/CSV cases, test management import files
└── .github/workflows/qa.yml    or the chosen CI tool's pipeline file
```

## Git, retention and handover

Tests and their sources are permanent and in git; run output is temporary; kit files never leave the consultant's copy.

| Path | In git | Kept for | In client handover |
| --- | --- | --- | --- |
| `tests/`, `pages/`, `api/`, `conftest.py`, `pytest.ini`, `pyproject.toml` | Yes | Permanent | Yes |
| `test_data/` | Yes | Permanent | Yes |
| `requirements/`, `scenarios/` | Yes | Permanent | Yes |
| `.env.example` | Yes | Permanent | Yes |
| CI pipeline file | Yes | Permanent | Yes |
| `project.json`, `memory/` | Yes | Permanent | No |
| `CLAUDE.md`, `.claude/`, `.mcp.json` | Yes | Permanent | No |
| `.env` | No | — | No |
| `runs/` reports and traces | No | 30 days; `summary.json` kept | Only through Export run |
| `logs/` | No | 30 days | No |
| `exports/` | No | Until deleted | Sent as files |

## Naming conventions

The agents follow these names, which `CLAUDE.md` lists so every generated file matches.

| Item | Pattern | Example |
| --- | --- | --- |
| Requirement | Jira key, or REQ-number for files and text | ACME-221 |
| Scenario | S-number | S-012 |
| Test file | `test_<feature>.py` | `test_checkout.py` |
| Test function | `test_<scenario>_<short_name>` | `test_s012_checkout_with_saved_card` |
| Page object | `<page>_page.py`, class `<Page>Page` | `checkout_page.py`, `CheckoutPage` |
| API client | `<resource>_api.py`, class `<Resource>Api` | `orders_api.py`, `OrdersApi` |
| Markers | `smoke`, `regression` | `@pytest.mark.smoke` |
| Test data file | `<environment>.json` | `staging.json` |
| Run folder | `<date>_<time>_run-<number>` | `2026-12-08_1705_run-23` |
| Log folder | `<date>` | `logs/2026-12-08/` |
| Cycle | Free name | Sprint 12 regression |
