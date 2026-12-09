"""Login page of the sample app (saucedemo.com)."""

from playwright_uiapi_core.base_page import BasePage


class LoginPage(BasePage):
    path = "/"

    def login(self, username: str, password: str) -> None:
        self.page.get_by_placeholder("Username").fill(username)
        self.page.get_by_placeholder("Password").fill(password)
        self.page.get_by_role("button", name="Login").click()
