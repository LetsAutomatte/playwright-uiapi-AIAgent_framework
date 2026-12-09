# playwright-uiapi-core

Shared pytest + Playwright framework for UI and API tests. Installing it registers a pytest plugin automatically.

## What it gives you
- `--env <name>`: loads `.env`, then `.env.<name>` on top
- `--base-url` filled from `BASE_URL` in `.env`
- Markers `smoke` and `regression` (smoke tests are also selected by `-m regression`)
- `settings` fixture (base URL, credentials) and `BasePage` for page objects

## Develop
```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -e .
playwright install chromium
cp .env.example .env   # fill in values
pytest -m smoke --browser chromium --html=reports/report.html --self-contained-html
```
