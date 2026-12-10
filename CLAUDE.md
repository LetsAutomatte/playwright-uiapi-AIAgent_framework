# CLAUDE.md — playwright-uiapi-core / QA Automation Starter Kit

## Who I am and what we are building
- I am Shruti, a QA automation consultant (14+ years, framework building). I am newer to Python: explain Python-specific choices briefly and keep code simple and readable.
- We are building a reusable QA Automation Starter Kit for freelance client work: AI agents create requirements docs, test cases and automation; plain code runs tests, reports and dashboards.
- Full plan: see `docs/PROJECT_CONTEXT.md` and the three design docs in `docs/`.

## Stack (decided)
- Python 3.13 (3.11+ supported), venv per project, pytest + pytest-playwright (Playwright for Python).
- pytest-rerunfailures (retries), pytest-xdist (parallel), pytest-html (report), python-dotenv, python-json-logger, PyYAML.
- Private tool later: FastAPI + Uvicorn, Typer CLI, openpyxl, python-docx, fpdf2, httpx, GitPython, APScheduler.
- AI runs only through Claude Code (subagents + slash commands, headless `claude -p` from the UI). No LangChain, no Ollama, no API key.

## Three repositories
1. `playwright-uiapi-core` — pytest plugin (wheel), import name `playwright_uiapi_core`, registered via the `pytest11` entry point. Goes to clients as a dependency.
2. `qa-kit` — private tool (CLI, web UI, agents, connectors). Never goes to clients.
3. One client project per client, created by `qa-kit init <name>`, runs with plain `pytest`.

## Where the AI agents live (decision, December 2026)
- Agents and slash commands are in `.claude/agents/` and `.claude/commands/` of THIS repo (`playwright-uiapi-core`), at the repo root, never inside `src/`, so the wheel does not contain them.
- Requirement documents and drawings go in the client project: `../toolshop-demo/requirements/<doc>/` (`source/`, `stories/`, `analysis/`, `exports/`); scenarios will go in `../toolshop-demo/scenarios/`. Plain-code tools are in `tools/` of this repo (import requirements, render flows, export/import the client sheet), not in `src/`.
- Generated page objects, API clients and tests go into the demo project `../toolshop-demo`, not into this repo's `tests/` (those test the plugin itself).
- Never hand this repo to a client as a folder; give them the wheel, or remove `.claude/` first.

## Client project structure (decision, December 2026)
- ONE standard layout for every client: see `docs/CLIENT_PROJECT_STRUCTURE.md`. Agents follow it and never invent another one.
- Layer first, then module: `scenarios/<doc>/ui|api/<module>/<STORY>.md` and `tests/ui|api/<module>/test_<feature>.py`; pages and API clients also by module.
- Module names come from `requirements/<doc>/modules.md`. Cross-layer rules are written once per layer.

## Rules for all code
- Keep `playwright-uiapi-core` small: fixtures, config/.env loading, login sessions (storage state per role), test data, BasePage, base API client, health check, results files, JSON logs.
- Markers: `smoke`, `regression` (smoke is a subset of regression). Run: `pytest -m smoke`.
- Browsers via pytest-playwright `--browser chromium|firefox|webkit`, `--browser-channel chrome|msedge`.
- Results per run: `runs/<date>_<time>_run-<n>/results.json` and `summary.json`.
- Logs: JSON lines, ISO 8601 timestamps with time zone, `logs/<date>/`, secrets masked. Logs and reports kept 30 days max; run summaries kept.
- Secrets only in `.env` (never committed, never printed, never sent to AI). Keep `.env.example` with empty values.
- Naming: `test_<feature>.py`, `test_<scenario>_<short_name>`, `<page>_page.py` / `<Page>Page`, `<resource>_api.py` / `<Resource>Api`, scenarios `S-012`.
- Healer may change locators only, never assertions.
- Running tests uses no AI. AI is used only to create or fix requirements, cases and code.

## How to work with me
- Work in small steps; show me the plan before large changes and explain each new file in one or two lines.
- Prefer Sonnet-level effort; I am on Claude Pro, so avoid unnecessary long outputs.
- Ask before deleting files or changing anything outside this project.
- Flow per story: analyse -> scenarios (Excel sheet) -> review -> manual run (UI via Playwright MCP, report) -> decisions -> automation. See `docs/CLIENT_PROJECT_STRUCTURE.md`.
