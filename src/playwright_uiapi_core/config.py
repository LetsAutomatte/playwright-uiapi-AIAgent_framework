"""Load settings from .env files.

`.env` is always loaded first. If an environment name is given (pytest --env staging),
`.env.staging` is loaded on top and overrides matching values.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values


@dataclass(frozen=True)
class User:
    role: str
    username: str
    password: str = field(default="", repr=False)


@dataclass(frozen=True)
class Settings:
    env: str
    base_url: str
    # API address; falls back to BASE_URL when API_BASE_URL is not set.
    api_base_url: str = ""
    # Extra URLs the health check calls before a run (HEALTH_URLS, comma separated).
    health_urls: tuple[str, ...] = ()
    # Log in again when a saved session is older than this (many apps expire tokens after 5 min).
    session_max_age: int = 240
    # Logs and reports older than this many days are deleted at the start of a run.
    retention_days: int = 30
    # HTML attribute used by page.get_by_test_id(), e.g. "data-test" (Playwright default: data-testid).
    test_id_attribute: str = ""
    username: str = ""
    # repr=False keeps the password out of printed output and error messages.
    password: str = field(default="", repr=False)
    # Every secret value from .env, so the logger can mask them.
    secrets: tuple[str, ...] = field(default=(), repr=False)
    # All values read from the .env files (kept for user() below).
    values: dict = field(default_factory=dict, repr=False)

    def user(self, role: str = "app") -> User:
        """Credentials for a role: role "admin" reads ADMIN_USERNAME and ADMIN_PASSWORD."""
        prefix = role.upper()
        username = _lookup(f"{prefix}_USERNAME", self.values)
        if not username:
            raise KeyError(f"No user for role '{role}': set {prefix}_USERNAME and {prefix}_PASSWORD in .env")
        return User(role, username, _lookup(f"{prefix}_PASSWORD", self.values))


def _lookup(key: str, values: dict) -> str:
    # Real environment variables win (useful in CI), then the .env files.
    return os.environ.get(key) or values.get(key) or ""


# Any .env key containing one of these words is treated as a secret.
SECRET_WORDS = ("PASSWORD", "SECRET", "TOKEN", "KEY")


def load_settings(root: Path, env: str | None = None) -> Settings:
    values: dict[str, str | None] = {}
    values.update(dotenv_values(root / ".env"))
    if env:
        env_file = root / f".env.{env}"
        if not env_file.exists():
            raise FileNotFoundError(f"--env {env} given but {env_file.name} not found")
        values.update(dotenv_values(env_file))

    def get(key: str) -> str:
        return _lookup(key, values)

    return Settings(
        env=env or "default",
        base_url=get("BASE_URL").rstrip("/"),
        api_base_url=(get("API_BASE_URL") or get("BASE_URL")).rstrip("/"),
        health_urls=tuple(url.strip() for url in get("HEALTH_URLS").split(",") if url.strip()),
        session_max_age=int(get("SESSION_MAX_AGE_SECONDS") or 240),
        retention_days=int(get("RETENTION_DAYS") or 30),
        test_id_attribute=get("TEST_ID_ATTRIBUTE"),
        username=get("APP_USERNAME"),
        password=get("APP_PASSWORD"),
        secrets=tuple(
            get(key) for key in values if any(word in key.upper() for word in SECRET_WORDS) and get(key)
        ),
        values=values,
    )
