"""BasePage: parent class for all page objects."""

from playwright.sync_api import Page


class BasePage:
    # Each page object sets its own path, e.g. "/" or "/inventory.html".
    path: str = "/"

    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self) -> "BasePage":
        """Go to this page. The path is relative to --base-url."""
        self.page.goto(self.path)
        return self

    def title(self) -> str:
        return self.page.title()
