"""Product details page of practicesoftwaretesting.com."""

from playwright_uiapi_core.base_page import BasePage


class ProductPage(BasePage):
    @property
    def name(self):
        return self.page.get_by_test_id("product-name")

    def add_to_cart(self) -> None:
        self.page.get_by_test_id("add-to-cart").click()

    @property
    def cart_quantity(self):
        return self.page.get_by_test_id("cart-quantity")
