import re

import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage

# pytester: pytest's built-in helper for testing plugins (runs pytest in a temp folder).
pytest_plugins = ["pytester"]


@pytest.fixture
def login_steps():
    """How to log in to the sample app. Used by login_as() from playwright-uiapi-core."""

    def steps(page, user):
        login_page = LoginPage(page)
        login_page.open()
        login_page.login(user.username, user.password)
        expect(page).to_have_url(re.compile(r"/inventory\.html$"))  # login worked

    return steps
