"""pytest entry point: options, markers, settings and shared fixtures.

pytest finds this module through the `pytest11` entry point in pyproject.toml.
"""

import pytest

from playwright_uiapi_core.config import Settings, load_settings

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


# tryfirst=True: run before pytest applies `-m`, so `-m regression` also selects smoke tests.
@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if item.get_closest_marker("smoke") and not item.get_closest_marker("regression"):
            item.add_marker(pytest.mark.regression)


@pytest.fixture(scope="session")
def settings(pytestconfig: pytest.Config) -> Settings:
    """Settings for the chosen environment (base URL, credentials)."""
    return pytestconfig.stash[SETTINGS_KEY]
