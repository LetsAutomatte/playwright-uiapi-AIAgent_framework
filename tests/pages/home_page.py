"""Home page (product list and search) of practicesoftwaretesting.com."""

from playwright_uiapi_core.base_page import BasePage


class HomePage(BasePage):
    path = "/"

    @property
    def product_names(self):
        return self.page.get_by_test_id("product-name")

    def search(self, text: str) -> None:
        self.page.get_by_test_id("search-query").fill(text)
        # Wait for the search API answer, so we never read the old (unfiltered) product list.
        with self.page.expect_response("**/products/search**"):
            self.page.get_by_test_id("search-submit").click()
        self.page.wait_for_load_state("networkidle")

    def open_product(self, name: str) -> None:
        self.product_names.filter(has_text=name).first.click()
