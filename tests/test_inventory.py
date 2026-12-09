"""Inventory feature: uses login_as, so no test goes through the login screen."""

import pytest
from playwright.sync_api import expect

from pages.inventory_page import InventoryPage


@pytest.mark.smoke
def test_s002_inventory_shows_products(login_as) -> None:
    inventory = InventoryPage(login_as())
    inventory.open()
    expect(inventory.items).to_have_count(6)


@pytest.mark.regression
def test_s003_add_product_to_cart(login_as) -> None:
    inventory = InventoryPage(login_as())
    inventory.open()
    inventory.add_to_cart("Sauce Labs Backpack")
    expect(inventory.cart_badge).to_have_text("1")
