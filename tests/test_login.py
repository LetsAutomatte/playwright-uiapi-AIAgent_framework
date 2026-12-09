"""Login feature on practicesoftwaretesting.com."""

import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage


@pytest.mark.smoke
def test_s001_login_customer(page: Page, settings) -> None:
    user = settings.user("customer")
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(user.username, user.password)

    expect(page).to_have_url(f"{settings.base_url}/account")
    expect(login_page.user_menu).to_be_visible()


@pytest.mark.regression
def test_s002_login_wrong_password(page: Page, settings) -> None:
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(settings.user("customer").username, "wrong-password")

    expect(page.get_by_test_id("login-error")).to_be_visible()
    expect(page).to_have_url(f"{settings.base_url}/auth/login")
