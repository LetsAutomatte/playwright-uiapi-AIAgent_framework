"""Test data: load YAML/JSON files, make unique values, clean up created records.

Data files live in the client project's data/ folder:
    data/products.yaml          used in every environment
    data/staging/products.yaml  used instead when running with --env staging

In a test:
    def test_s020_search(load_data):
        products = load_data("products")          # dict/list from data/products.yaml

    def test_s021_create_user(api_as, cleanup):
        email = unique("user") + "@example.com"   # e.g. user-1a2b3c4d@example.com
        user_id = UsersApi(api_as("admin")).post(data={"email": email}).json()["id"]
        cleanup(lambda: UsersApi(api_as("admin")).delete(f"/{user_id}"))  # runs after the test
"""

import json
import logging
import uuid
from pathlib import Path
from typing import Any, Callable

import pytest
import yaml

from playwright_uiapi_core.config import Settings
from playwright_uiapi_core.log_setup import LOGGER_NAME

log = logging.getLogger(LOGGER_NAME)


def read_data_file(data_dir: Path, name: str, env: str | None = None) -> Any:
    """Load data/<name>.yaml (or .yml / .json); data/<env>/<name>.* wins if it exists."""
    folders = ([data_dir / env] if env else []) + [data_dir]
    for folder in folders:
        for suffix in (".yaml", ".yml", ".json"):
            path = folder / f"{name}{suffix}"
            if path.exists():
                text = path.read_text(encoding="utf-8")
                return json.loads(text) if suffix == ".json" else yaml.safe_load(text)
    raise FileNotFoundError(f"No data file '{name}' (.yaml/.yml/.json) in {data_dir}")


def unique(prefix: str = "test") -> str:
    """A value that is different every time, e.g. 'test-1a2b3c4d'. Good for names and emails."""
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


@pytest.fixture
def load_data(pytestconfig: pytest.Config, settings: Settings) -> Callable[[str], Any]:
    """Returns a function: load_data("products") -> content of data/products.yaml."""
    env = settings.env if settings.env != "default" else None
    data_dir = pytestconfig.rootpath / "data"
    return lambda name: read_data_file(data_dir, name, env)


@pytest.fixture
def cleanup():
    """Register clean-up steps; they run after the test, last registered first.

    A failing clean-up step is logged as a warning and does not hide the test result.
    """
    steps: list[Callable[[], Any]] = []
    yield steps.append
    for step in reversed(steps):
        try:
            step()
        except Exception as error:  # noqa: BLE001 - keep going with the other steps
            log.warning("cleanup step failed", extra={"error": str(error)})
