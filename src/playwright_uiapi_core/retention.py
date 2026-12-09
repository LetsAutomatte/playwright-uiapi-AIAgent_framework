"""Delete old logs and reports (default: older than 30 days). Run summaries are kept.

- logs/<date>/            whole folder deleted when the date is too old
- reports/                files deleted when last changed too long ago
- runs/<run>/             JSON files (results.json, summary.json) kept; other files
                          (screenshots, traces added later) deleted when too old
"""

import shutil
import time
from datetime import datetime, timedelta
from pathlib import Path


def remove_old_files(root: Path, days: int = 30) -> list[Path]:
    """Delete old files under root; returns what was deleted."""
    removed: list[Path] = []
    cutoff_date = datetime.now().date() - timedelta(days=days)
    cutoff_time = time.time() - days * 24 * 3600

    for folder in _subfolders(root / "logs"):
        try:
            folder_date = datetime.strptime(folder.name, "%Y-%m-%d").date()
        except ValueError:
            continue  # not a date folder: leave it alone
        if folder_date < cutoff_date:
            shutil.rmtree(folder)
            removed.append(folder)

    old_report_files = [p for p in _files(root / "reports") if p.stat().st_mtime < cutoff_time]
    old_run_files = [
        p for p in _files(root / "runs") if p.suffix != ".json" and p.stat().st_mtime < cutoff_time
    ]
    for path in old_report_files + old_run_files:
        path.unlink()
        removed.append(path)

    return removed


def _subfolders(folder: Path) -> list[Path]:
    return [p for p in folder.iterdir() if p.is_dir()] if folder.is_dir() else []


def _files(folder: Path) -> list[Path]:
    return [p for p in folder.rglob("*") if p.is_file()] if folder.is_dir() else []
