"""Inventory (products) page of the sample app."""

from playwright_uiapi_core.base_page import BasePage


class InventoryPage(BasePage):
    path = "/inventory.html"

    @property
    def items(self):
        return self.page.locator(".inventory_item")

    def add_to_cart(self, product_name: str) -> None:
        self.items.filter(has_text=product_name).get_by_role("button", name="Add to cart").click()

    @property
    def cart_badge(self):
        return self.page.locator(".shopping_cart_badge")
