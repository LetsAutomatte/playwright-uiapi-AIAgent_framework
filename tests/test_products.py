"""Products feature (UI) on practicesoftwaretesting.com; uses login_as, so no login screen."""

import pytest
from playwright.sync_api import Page, expect

from pages.home_page import HomePage
from pages.product_page import ProductPage


@pytest.mark.smoke
def test_s003_home_shows_products(page: Page) -> None:
    home = HomePage(page)
    home.open()
    expect(home.product_names).to_have_count(9)  # first page of the product list


@pytest.mark.regression
def test_s004_search_pliers(login_as) -> None:
    home = HomePage(login_as("customer"))
    home.open()
    home.search("pliers")
    expect(home.product_names.first).to_contain_text("Pliers")
    for name in home.product_names.all_inner_texts():
        assert "pliers" in name.lower()


@pytest.mark.regression
def test_s005_customer_adds_product_to_cart(login_as) -> None:
    page = login_as("customer")
    home = HomePage(page)
    home.open()
    home.open_product("Combination Pliers")

    product = ProductPage(page)
    expect(product.name).to_have_text("Combination Pliers")
    product.add_to_cart()
    expect(product.cart_quantity).to_have_text("1")
