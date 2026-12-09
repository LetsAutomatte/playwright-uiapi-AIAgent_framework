"""pytest entry point: options, markers, settings, logging, results and shared fixtures.

pytest finds this module through the `pytest11` entry point in pyproject.toml.
"""

import pytest

# Importing fixtures here makes pytest register them for every project using the plugin.
from playwright_uiapi_core.auth import _auth_states, login_as, login_steps  # noqa: F401
from playwright_uiapi_core.config import Settings, load_settings
from playwright_uiapi_core.log_setup import close_logging, setup_logging
from playwright_uiapi_core.results import RunRecorder, create_run_dir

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
        run_dir = create_run_dir(config.rootpath / "runs")
        info = {
            "env": settings.env,
            "base_url": settings.base_url,
            "markers": config.option.markexpr or None,  # the -m expression, e.g. "smoke"
            "command": "pytest " + " ".join(config.invocation_params.args),
        }
        config.pluginmanager.register(RunRecorder(run_dir, info), "uiapi_run_recorder")
        log.info("run started", extra={"run_id": run_dir.name, **info})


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
