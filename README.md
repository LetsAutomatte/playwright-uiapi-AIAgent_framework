# playwright-uiapi-core

Shared pytest + Playwright framework for UI and API tests. Installing it registers a pytest plugin automatically.

## What it gives you
- `--env <name>`: loads `.env`, then `.env.<name>` on top
- `--base-url` filled from `BASE_URL` in `.env`
- Markers `smoke` and `regression` (smoke tests are also selected by `-m regression`)
- `settings` fixture (base URL, credentials) and `BasePage` for page objects
- `login_as(role)` fixture: logs in once per role per run and reuses the session (define `login_steps` in your `conftest.py`, see `auth.py`)
- `BaseApi` + `api_request` / `api_as(role)` fixtures for API tests (define `api_login_steps` in `conftest.py`, see `api.py`)
- Health check before each run: stops with a clear message if the app is down (`--skip-health` to turn off)
- `load_data("name")` reads `data/<name>.yaml` (or `data/<env>/<name>.yaml`), `unique("user")` for unique values, `cleanup(step)` runs after the test
- Logs and reports older than `RETENTION_DAYS` (30) deleted at run start; run summaries kept
- `TEST_ID_ATTRIBUTE` in `.env` (e.g. `data-test`) makes `page.get_by_test_id()` use your app's attribute
- Per run: `runs/<date>_<time>_run-<n>/results.json` and `summary.json`
- JSON logs in `logs/<date>/run.log`, secrets from `.env` masked as `****`

## Develop
```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -e .
playwright install chromium
cp .env.example .env   # fill in values
pytest -m smoke --browser chromium --html=reports/report.html --self-contained-html
```
