"""pytest entry point: options, markers, settings, logging, results and shared fixtures.

pytest finds this module through the `pytest11` entry point in pyproject.toml.
"""

import logging

import pytest

# Importing fixtures here makes pytest register them for every project using the plugin.
from playwright_uiapi_core.api import _api_sessions, api_as, api_login_steps, api_request  # noqa: F401
from playwright_uiapi_core.auth import _auth_states, login_as, login_steps  # noqa: F401
from playwright_uiapi_core.config import Settings, load_settings
from playwright_uiapi_core.data import cleanup, load_data  # noqa: F401
from playwright_uiapi_core.health import check_health, urls_to_check
from playwright_uiapi_core.log_setup import LOGGER_NAME, close_logging, setup_logging
from playwright_uiapi_core.results import RunRecorder, create_run_dir
from playwright_uiapi_core.retention import remove_old_files

# Key for storing Settings on the pytest config object.
SETTINGS_KEY = pytest.StashKey[Settings]()

MARKERS = {
    "smoke": "quick critical checks (also counted as regression)",
    "regression": "full regression suite",
}


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--env",
        default=None,
        help="environment name; loads .env.<name> on top of .env",
    )
    parser.addoption(
        "--skip-health",
        action="store_true",
        help="do not check that the app is reachable before the run",
    )


def pytest_configure(config: pytest.Config) -> None:
    for name, description in MARKERS.items():
        config.addinivalue_line("markers", f"{name}: {description}")

    settings = load_settings(config.rootpath, config.getoption("--env"))
    # Stash the settings on the config object so fixtures can read them.
    config.stash[SETTINGS_KEY] = settings

    # pytest-playwright reads --base-url; fill it from .env if not given on the command line.
    # Then page.goto("/inventory.html") works with a relative path.
    if not config.getoption("base_url", default=None) and settings.base_url:
        config.option.base_url = settings.base_url

    log = setup_logging(config.rootpath, settings.secrets)

    # With pytest-xdist (-n 4) there is one main process plus workers. Only the main
    # process writes results; it receives every worker's test reports anyway.
    is_worker = hasattr(config, "workerinput")
    if not is_worker and not config.option.collectonly:
        removed = remove_old_files(config.rootpath, settings.retention_days)
        if removed:
            log.info("old logs and reports deleted", extra={"count": len(removed)})

        run_dir = create_run_dir(config.rootpath / "runs")
        info = {
            "env": settings.env,
            "base_url": settings.base_url,
            "markers": config.option.markexpr or None,  # the -m expression, e.g. "smoke"
            "command": "pytest " + " ".join(config.invocation_params.args),
        }
        config.pluginmanager.register(RunRecorder(run_dir, info), "uiapi_run_recorder")
        log.info("run started", extra={"run_id": run_dir.name, **info})


def pytest_sessionstart(session: pytest.Session) -> None:
    """Health check before any test runs (main process only, not for --collect-only)."""
    config = session.config
    if hasattr(config, "workerinput") or config.option.collectonly or config.getoption("--skip-health"):
        return
    urls = urls_to_check(config.stash[SETTINGS_KEY])
    if not urls:
        return
    problems = check_health(urls)
    log = logging.getLogger(LOGGER_NAME)
    if problems:
        log.error("health check failed", extra={"problems": problems})
        # pytest.exit stops the whole run; returncode 3 = "internal error" in pytest terms.
        pytest.exit("Health check failed: " + "; ".join(problems) + " (use --skip-health to run anyway)", returncode=3)
    log.info("health check passed", extra={"urls": urls})


def pytest_unconfigure(config: pytest.Config) -> None:
    close_logging()


# tryfirst=True: run before pytest applies `-m`, so `-m regression` also selects smoke tests.
@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if item.get_closest_marker("smoke") and not item.get_closest_marker("regression"):
            item.add_marker(pytest.mark.regression)

        # Attach markers and browser to the test, so they appear in results.json.
        # user_properties travel with each test report (also from xdist workers).
        markers = [name for name in MARKERS if item.get_closest_marker(name)]
        callspec = getattr(item, "callspec", None)
        browser = callspec.params.get("browser_name") if callspec else None
        item.user_properties += [("markers", markers), ("browser", browser)]


@pytest.fixture(scope="session")
def settings(pytestconfig: pytest.Config) -> Settings:
    """Settings for the chosen environment (base URL, credentials)."""
    return pytestconfig.stash[SETTINGS_KEY]


@pytest.fixture(scope="session", autouse=True)
def _test_id_attribute(request: pytest.FixtureRequest, settings: Settings) -> None:
    """If TEST_ID_ATTRIBUTE is set (e.g. data-test), page.get_by_test_id() uses that attribute."""
    if settings.test_id_attribute:
        # Only start Playwright when needed, so tests without a browser stay fast.
        playwright = request.getfixturevalue("playwright")
        playwright.selectors.set_test_id_attribute(settings.test_id_attribute)
