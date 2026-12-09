"""Environment health check: before a run, make sure the app answers.

If BASE_URL, API_BASE_URL or a HEALTH_URLS entry is unreachable or returns a 5xx
status, the run stops with a clear message instead of many confusing failures.
A 4xx status still counts as "up" (the server answered).
"""

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

from playwright_uiapi_core.config import Settings


def urls_to_check(settings: Settings) -> list[str]:
    urls = [settings.base_url, settings.api_base_url, *settings.health_urls]
    return list(dict.fromkeys(url for url in urls if url))  # drop empty values and duplicates


def check_health(urls: list[str], timeout_ms: int = 15000) -> list[str]:
    """Return a list of problems; an empty list means everything is up."""
    problems = []
    with sync_playwright() as playwright:
        request = playwright.request.new_context()
        for url in urls:
            try:
                response = request.get(url, timeout=timeout_ms)
                if response.status >= 500:
                    problems.append(f"{url} is down (status {response.status})")
            except PlaywrightError as error:
                reason = str(error).splitlines()[0]
                problems.append(f"{url} is unreachable ({reason})")
        request.dispose()
    return problems
