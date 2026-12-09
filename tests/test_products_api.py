"""Products and users API of practicesoftwaretesting.com."""

import pytest

from playwright_uiapi_core.api import BaseApi


class ProductsApi(BaseApi):
    path = "/products"


class UsersApi(BaseApi):
    path = "/users"


@pytest.mark.smoke
def test_s006_products_api_lists_products(api_request) -> None:
    response = ProductsApi(api_request).get(params={"page": 1})
    assert response.status == 200
    body = response.json()
    assert body["total"] > 0
    assert len(body["data"]) > 0


@pytest.mark.regression
def test_s007_products_api_search(api_request) -> None:
    response = ProductsApi(api_request).get("/search", params={"q": "pliers"})
    assert response.status == 200
    names = [product["name"] for product in response.json()["data"]]
    assert names and all("pliers" in name.lower() for name in names)


@pytest.mark.regression
def test_s008_users_me_as_customer(api_as, settings) -> None:
    response = UsersApi(api_as("customer")).get("/me")
    assert response.status == 200
    assert response.json()["email"] == settings.user("customer").username


@pytest.mark.regression
def test_s009_users_me_needs_login(api_request) -> None:
    assert UsersApi(api_request).get("/me").status == 401
