"""Login page of practicesoftwaretesting.com."""

from playwright_uiapi_core.base_page import BasePage


class LoginPage(BasePage):
    path = "/auth/login"

    def login(self, email: str, password: str) -> None:
        self.page.get_by_test_id("email").fill(email)
        self.page.get_by_test_id("password").fill(password)
        self.page.get_by_test_id("login-submit").click()

    @property
    def user_menu(self):
        """The menu with the user's name, shown after a successful login."""
        return self.page.get_by_test_id("nav-menu")
