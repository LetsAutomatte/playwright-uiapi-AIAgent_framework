"""Login feature: smoke tests against the sample app."""

import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage


@pytest.mark.smoke
def test_s001_login_standard_user(page: Page, settings) -> None:
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(settings.username, settings.password)

    expect(page).to_have_url(f"{settings.base_url}/inventory.html")
    expect(page.get_by_text("Products")).to_be_visible()
