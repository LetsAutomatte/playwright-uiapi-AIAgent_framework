"""Load settings from .env files.

`.env` is always loaded first. If an environment name is given (pytest --env staging),
`.env.staging` is loaded on top and overrides matching values.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values


@dataclass(frozen=True)
class Settings:
    env: str
    base_url: str
    username: str = ""
    # repr=False keeps the password out of printed output and error messages.
    password: str = field(default="", repr=False)
    # Every secret value from .env, so the logger can mask them.
    secrets: tuple[str, ...] = field(default=(), repr=False)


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
        # Real environment variables win (useful in CI), then the .env files.
        return os.environ.get(key) or values.get(key) or ""

    return Settings(
        env=env or "default",
        base_url=get("BASE_URL").rstrip("/"),
        username=get("APP_USERNAME"),
        password=get("APP_PASSWORD"),
        secrets=tuple(
            get(key) for key in values if any(word in key.upper() for word in SECRET_WORDS) and get(key)
        ),
    )
