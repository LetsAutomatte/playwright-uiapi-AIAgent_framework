"""Log in once per role and reuse the session (Playwright storageState).

The client project defines HOW to log in, in its conftest.py:

    @pytest.fixture
    def login_steps():
        def steps(page, user):
            ...fill username/password, click Login, check login worked...
        return steps

Tests then ask for a logged-in page:

    def test_something(login_as):
        page = login_as("admin")   # uses ADMIN_USERNAME / ADMIN_PASSWORD from .env

The first login_as("admin") in a run performs the login; later calls reuse the saved
session (kept in memory only, never written to disk).
"""

import logging
from typing import Callable

import pytest
from playwright.sync_api import Browser, Page

from playwright_uiapi_core.config import Settings, User
from playwright_uiapi_core.log_setup import LOGGER_NAME

log = logging.getLogger(LOGGER_NAME)


@pytest.fixture
def login_steps() -> Callable[[Page, User], None]:
    """Placeholder: the client project must define its own login_steps in conftest.py."""
    pytest.fail("login_as needs a 'login_steps' fixture in conftest.py (see playwright_uiapi_core.auth)")


@pytest.fixture(scope="session")
def _auth_states() -> dict:
    """Saved sessions for this run, key: (browser, role)."""
    return {}


@pytest.fixture
def login_as(new_context, browser: Browser, settings: Settings, login_steps, _auth_states) -> Callable[..., Page]:
    """Returns a function: login_as(role="app") -> a new page that is already logged in."""

    def _login_as(role: str = "app") -> Page:
        key = (browser.browser_type.name, role)
        if key not in _auth_states:
            user = settings.user(role)
            # new_context (from pytest-playwright) also records traces/screenshots if enabled.
            login_context = new_context()
            login_steps(login_context.new_page(), user)
            _auth_states[key] = login_context.storage_state()
            login_context.close()
            log.info("logged in", extra={"role": role, "browser": key[0]})

        context = new_context(storage_state=_auth_states[key])
        return context.new_page()

    return _login_as
