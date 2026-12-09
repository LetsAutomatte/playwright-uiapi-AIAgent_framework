"""Runtime tests for BaseApi, api_request and api_as, against the local app."""

import pytest

SAMPLE_API_TESTS = """
import pytest
from playwright_uiapi_core.api import BaseApi


class ItemsApi(BaseApi):
    path = "/items"


class MeApi(BaseApi):
    path = "/me"


@pytest.fixture
def api_login_steps():
    def steps(request, user):
        response = request.post("login", data={"email": user.username, "password": user.password})
        return response.json()["access_token"]
    return steps


def test_get_without_login(api_request):
    response = ItemsApi(api_request).get("/1")
    assert response.status == 200
    assert response.json() == {"id": 1}


def test_me_needs_login(api_request):
    assert MeApi(api_request).get().status == 401


def test_api_as_sends_token(api_as):
    response = MeApi(api_as("customer")).get()
    assert response.status == 200
    assert response.json() == {"user": "jane@example.com"}


def test_api_as_reuses_login(api_as):
    assert MeApi(api_as("customer")).get().status == 200
"""


def test_s004_base_api_and_api_as(pytester: pytest.Pytester, local_app) -> None:
    pytester.makefile(
        "",
        **{".env": f"API_BASE_URL={local_app.url}/api\nCUSTOMER_USERNAME=jane@example.com\nCUSTOMER_PASSWORD=pw\n"},
    )
    pytester.makepyfile(test_sample=SAMPLE_API_TESTS)
    result = pytester.runpytest_subprocess()
    result.assert_outcomes(passed=4)
    assert local_app.login_count == 1  # logged in once, reused by the next test

    log_text = next((pytester.path / "logs").glob("*/run.log")).read_text()
    assert '"message": "api call"' in log_text
