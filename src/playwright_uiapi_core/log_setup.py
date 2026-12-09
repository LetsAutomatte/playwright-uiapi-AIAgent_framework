"""JSON log lines with local ISO 8601 timestamps; secrets are masked.

Logs go to logs/<date>/run.log, one JSON object per line. Example:
{"timestamp": "2026-12-09T14:30:05+05:30", "level": "INFO", "message": "test finished", ...}
"""

import json
import logging
from datetime import datetime
from pathlib import Path

from pythonjsonlogger.json import JsonFormatter

LOGGER_NAME = "playwright_uiapi_core"
MASK = "****"


class MaskingJsonFormatter(JsonFormatter):
    def __init__(self, secrets: tuple[str, ...]) -> None:
        super().__init__("%(levelname)s %(name)s %(message)s", rename_fields={"levelname": "level"})
        self.secrets = secrets

    def add_fields(self, log_data, record, message_dict) -> None:
        # Put the local-time timestamp first, e.g. 2026-12-09T14:30:05.123+05:30
        created = datetime.fromtimestamp(record.created).astimezone()
        log_data["timestamp"] = created.isoformat(timespec="milliseconds")
        super().add_fields(log_data, record, message_dict)

    def format(self, record: logging.LogRecord) -> str:
        line = super().format(record)
        for secret in self.secrets:
            # Replace the plain value and its JSON-escaped form (in case it has quotes etc.).
            line = line.replace(secret, MASK).replace(json.dumps(secret)[1:-1], MASK)
        return line


def setup_logging(root: Path, secrets: tuple[str, ...] = ()) -> logging.Logger:
    """Send the kit's log lines to logs/<today>/run.log. Safe to call more than once."""
    log_dir = root / "logs" / datetime.now().strftime("%Y-%m-%d")
    log_dir.mkdir(parents=True, exist_ok=True)

    handler = logging.FileHandler(log_dir / "run.log", encoding="utf-8")
    handler.setFormatter(MaskingJsonFormatter(secrets))

    logger = logging.getLogger(LOGGER_NAME)
    close_logging()  # remove handlers from an earlier call
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


def close_logging() -> None:
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)
