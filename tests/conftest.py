import re

import pytest
from playwright.sync_api import expect

from local_app import start_local_app
from pages.login_page import LoginPage

# pytester: pytest's built-in helper for testing plugins (runs pytest in a temp folder).
pytest_plugins = ["pytester"]


@pytest.fixture
def login_steps():
    """How to log in through the UI. Used by login_as() from playwright-uiapi-core."""

    def steps(page, user):
        login_page = LoginPage(page)
        login_page.open()
        login_page.login(user.username, user.password)
        expect(login_page.user_menu).to_be_visible()  # login worked (customer and admin)
        expect(page).not_to_have_url(re.compile(r"/auth/login"))

    return steps


@pytest.fixture
def api_login_steps():
    """How to log in through the API. Used by api_as() from playwright-uiapi-core."""

    def steps(request, user):
        response = request.post("users/login", data={"email": user.username, "password": user.password})
        assert response.ok, f"API login failed for role '{user.role}': {response.status}"
        return response.json()["access_token"]  # sent as "Authorization: Bearer <token>"

    return steps


@pytest.fixture
def local_app():
    """A local web app on a free port (see local_app.py); stopped after the test."""
    server = start_local_app()
    yield server
    server.shutdown()
