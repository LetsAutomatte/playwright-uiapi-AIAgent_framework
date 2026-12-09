# QA Automation Starter Kit: Tech Stack

Dec 8, 2026 · @Shruti

The kit is built in Python 3.12 with pytest and Playwright for Python, packaged as two private wheels, with Claude Code running the AI agents.

## At a glance

&#91;embedded content: architecture · private tool, delivered project, outside systems\]

The qa-kit tool starts Claude Code, whose agents write and run the tests inside the client project; the project depends only on playwright-uiapi-core, Playwright and pytest, so it runs anywhere with `pytest`.

## Core stack

Use the latest stable release of each item at setup, then pin the versions in `pyproject.toml`.

| Layer | Technology | Version guidance | Purpose |
| --- | --- | --- | --- |
| Language | Python | 3.12 (3.11 or newer) | Framework, tests, CLI, UI server |
| Environment | venv and pip | Bundled with Python | One isolated environment per project |
| Packaging | pyproject.toml, `python -m build` | Latest | Builds the two private wheels |
| Browser automation | Playwright for Python | Latest stable | UI tests, API requests, traces, screenshots |
| Test runner | pytest with pytest-playwright | Latest | Markers (smoke, regression), fixtures, browser options |
| Retries and parallel runs | pytest-rerunfailures, pytest-xdist | Latest | `--reruns 2`, `-n auto` |
| Reporting | pytest-html | Latest | Single-file HTML report per run; JUnit XML for CI is built into pytest |
| UI app | FastAPI with Uvicorn | Latest | Local web UI and API for the kit |
| UI pages | HTML, CSS, plain JavaScript | — | Setup wizard, home screen, review screens, dashboard |
| CLI | Typer | Latest | `qa-kit init`, `start`, `doctor`, `update`, `export` |
| AI runtime | Claude Code | Latest | Runs the agents and slash commands, headless from the UI |
| Browser for agents | Playwright MCP | Latest | Lets the manual runner and automation agent drive a browser |
| Support runtime | Node.js | Current LTS | Needed only by Claude Code and Playwright MCP; no Node code is written |
| Version control | Git | Latest | Every change as a commit, undo, client repo |

## Libraries per piece

The core library stays small because it ships to clients; everything else lives in the private tool.

**playwright-uiapi-core (pytest plugin, goes to clients)**

| Need | Library |
| --- | --- |
| Browser and API automation | Playwright for Python (`APIRequestContext` for API tests) |
| Test runner, markers, fixtures, hooks | pytest, pytest-playwright |
| Retries and parallel runs | pytest-rerunfailures, pytest-xdist |
| Reports | pytest-html |
| Config and secrets | python-dotenv for `.env`, the standard `json` module for `project.json` and results files |
| Logs | Standard `logging` with python-json-logger for JSON log lines |
| Assertions | Plain `assert` and Playwright's `expect` |

**qa-kit (private tool)**

| Need | Library |
| --- | --- |
| Web UI and local API | FastAPI, Uvicorn |
| Command line | Typer |
| Scheduled cleanup (30-day retention) | APScheduler |
| Excel read and write | openpyxl |
| Word read and write | python-docx |
| PDF export | fpdf2 |
| OpenAPI and YAML files | PyYAML |
| Jira and test management calls | httpx, against their REST APIs |
| Git commits and undo | GitPython |
| Running Claude Code in headless mode | Standard `subprocess` calling `claude -p` |
| Logs | Standard `logging` with python-json-logger, same format as the core library |

## AI layer

All AI runs through Claude Code on the consultant's Claude Pro plan; no AI framework code is written.

- **Agents:** plain-English Markdown files in `.claude/agents/` (name, description, allowed tools, instructions). Seven agents: requirement analyst, test case writer, automation engineer, triage analyst, manual runner, healer, reporter.
- **Commands:** Markdown files in `.claude/commands/` (`/start`, `/automate`, `/run`, `/report`) that call the agents in order.
- **From the UI:** the FastAPI app starts Claude Code in headless mode (`claude -p "/automate ACME-221"`); agents write their results to files, which the UI reads.
- **Browser access:** Playwright MCP, configured in the project's `.mcp.json`, for the manual run and for checking locators.
- **Rules:** `CLAUDE.md` holds the coding style, folder rules and limits (the healer changes locators only).
- **Models (Pro plan mode):** Sonnet for main work, Haiku for triage, healer and summaries, no Opus.
- **Not used for running:** test runs, reports, the dashboard and re-runs use no AI.

## Integrations and CI

Version 1 connects to Jira only; other tools get import files until a client needs a direct link.

| System | Version 1 | Later | How |
| --- | --- | --- | --- |
| Jira | Read stories, create and link bugs | Change detection | Jira REST API with httpx, token in `.env` |
| Excel / Word | Read requirements, write cases and documents | — | openpyxl, python-docx |
| OpenAPI / Postman | Read API specs for API tests | — | PyYAML, `json` |
| Xray, TestRail, Azure DevOps | CSV/Excel import files | Direct push of cases and results | Their REST APIs |
| Zephyr, qTest, Qase | CSV/Excel import files | When a client asks | Their REST APIs |
| Slack / Teams | — | Run notifications | Webhooks |
| CI | Generated pipeline file with nightly schedule | — | GitHub Actions, GitLab CI, Jenkins or Azure Pipelines running `pytest` |

## Machine prerequisites

The consultant's laptop needs five tools; `qa-kit doctor` checks them all. A client machine or CI server needs only Python, the project's packages and the Playwright browsers.

| Tool | Needed for | Check |
| --- | --- | --- |
| Python 3.11+ with venv and pip | Framework, tests, kit UI | `python --version` |
| Playwright browsers | Running tests | `playwright install` |
| Node.js LTS | Claude Code and Playwright MCP | `node -v` |
| Claude Code, logged in to Claude Pro | AI agents | `claude --version` |
| Git | Commits, undo, client repos | `git --version` |

## Key decisions

Each choice favours simple, readable code, low running cost and easy maintenance.

| Decision | Choice | Instead of | Reason |
| --- | --- | --- | --- |
| Language | Python | Java, TypeScript | Short, readable code; pytest and its plugins cover runs, retries and reports; AI agents are language-neutral |
| Automation library | Playwright for Python | Selenium | Auto-waiting, tracing, API testing and multiple browsers built in; official pytest plugin; works with Playwright MCP |
| Test runner | pytest | unittest | Markers, fixtures and a large plugin set |
| Reports | pytest-html | Allure | One self-contained HTML file per run, no extra install; Allure can be added later |
| Packaging | Two private wheels | Copied template | One version update reaches every project; the core library registers itself as a pytest plugin |
| AI runtime | Claude Code on Claude Pro | LangChain + Ollama | No orchestration code to build; stronger results; no GPU machine; fixed monthly cost |
| UI | FastAPI + plain HTML/JS | React app | Stays in Python; little front-end to maintain |

## Sources

- [Claude pricing](https://claude.com/pricing)
- [Playwright Test Agents documentation](https://playwright.dev/docs/test-agents)
