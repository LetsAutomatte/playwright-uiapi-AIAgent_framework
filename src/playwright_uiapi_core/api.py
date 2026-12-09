"""Base API client on Playwright's request context (no browser needed).

In the client project, one class per resource (<resource>_api.py / <Resource>Api):

    class ProductsApi(BaseApi):
        path = "/products"

    def test_s010_list_products(api_request):
        response = ProductsApi(api_request).get(params={"page": 1})
        assert response.status == 200

For APIs that need a login, define api_login_steps in conftest.py and use api_as:

    @pytest.fixture
    def api_login_steps():
        def steps(request, user):
            response = request.post("users/login", data={"email": user.username, "password": user.password})
            return response.json()["access_token"]   # sent as "Authorization: Bearer <token>"
        return steps

    def test_s011_my_profile(api_as):
        response = ProfileApi(api_as("customer")).get()
"""

import logging
import time
from typing import Callable

import pytest
from playwright.sync_api import APIRequestContext, APIResponse, Playwright

from playwright_uiapi_core.config import Settings, User
from playwright_uiapi_core.log_setup import LOGGER_NAME

log = logging.getLogger(LOGGER_NAME)


class BaseApi:
    """Parent class for API clients. Each subclass sets `path`, e.g. "/products"."""

    path: str = ""

    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    def get(self, endpoint: str = "", **kwargs) -> APIResponse:
        return self.send("GET", endpoint, **kwargs)

    def post(self, endpoint: str = "", **kwargs) -> APIResponse:
        return self.send("POST", endpoint, **kwargs)

    def put(self, endpoint: str = "", **kwargs) -> APIResponse:
        return self.send("PUT", endpoint, **kwargs)

    def patch(self, endpoint: str = "", **kwargs) -> APIResponse:
        return self.send("PATCH", endpoint, **kwargs)

    def delete(self, endpoint: str = "", **kwargs) -> APIResponse:
        return self.send("DELETE", endpoint, **kwargs)

    def send(self, method: str, endpoint: str = "", **kwargs) -> APIResponse:
        """kwargs go to Playwright's fetch(): params=, data= (dict is sent as JSON), headers= ..."""
        # No leading "/", so the URL is added to API_BASE_URL (also when it ends in a path like /api/).
        url = (self.path + endpoint).lstrip("/")
        started = time.monotonic()
        response = self.request.fetch(url, method=method, **kwargs)
        log.info(
            "api call",
            extra={
                "method": method,
                "url": response.url,
                "status": response.status,
                "duration_ms": round((time.monotonic() - started) * 1000),
            },
        )
        return response


def _new_request_context(playwright: Playwright, settings: Settings, headers: dict | None = None):
    # The trailing "/" makes relative URLs keep any path in API_BASE_URL.
    return playwright.request.new_context(base_url=settings.api_base_url + "/", extra_http_headers=headers)


@pytest.fixture(scope="session")
def api_request(playwright: Playwright, settings: Settings):
    """Request context without login, pointing at API_BASE_URL (or BASE_URL)."""
    context = _new_request_context(playwright, settings)
    yield context  # code after yield runs once at the end of the run: clean-up
    context.dispose()


@pytest.fixture
def api_login_steps() -> Callable[[APIRequestContext, User], str | None]:
    """Placeholder: the client project must define its own api_login_steps in conftest.py."""
    pytest.fail("api_as needs an 'api_login_steps' fixture in conftest.py (see playwright_uiapi_core.api)")


@pytest.fixture(scope="session")
def _api_sessions():
    """Logged-in request contexts for this run. key: role, value: (login time, context)."""
    sessions: dict = {}
    yield sessions
    for _, context in sessions.values():
        context.dispose()


@pytest.fixture
def api_as(playwright: Playwright, settings: Settings, api_login_steps, _api_sessions) -> Callable[..., APIRequestContext]:
    """Returns a function: api_as(role="app") -> a request context that is logged in."""

    def _api_as(role: str = "app") -> APIRequestContext:
        if role in _api_sessions and time.monotonic() - _api_sessions[role][0] <= settings.session_max_age:
            return _api_sessions[role][1]

        if role in _api_sessions:  # too old: throw away and log in again
            _api_sessions.pop(role)[1].dispose()

        context = _new_request_context(playwright, settings)
        token = api_login_steps(context, settings.user(role))
        if token:
            # Token login: use a new context that sends the token with every request.
            context.dispose()
            context = _new_request_context(playwright, settings, {"Authorization": f"Bearer {token}"})
        # No token returned: the login set cookies, so keep using the same context.
        _api_sessions[role] = (time.monotonic(), context)
        log.info("api logged in", extra={"role": role})
        return context

    return _api_as
