"""Write results.json and summary.json for each run.

Folder per run: runs/<date>_<time>_run-<n>/
- results.json: one entry per test (status, duration, error, markers, browser, reruns)
- summary.json: totals and pass rate for the whole run

The dashboard, triage rules and "re-run failed" will read these files later.
"""

import json
import logging
import re
from datetime import datetime
from pathlib import Path

import pytest

from playwright_uiapi_core.log_setup import LOGGER_NAME

log = logging.getLogger(LOGGER_NAME)


def now_iso() -> str:
    """Current local time with time zone, e.g. 2026-12-09T14:30:05+05:30"""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def create_run_dir(runs_root: Path) -> Path:
    """Create runs/<date>_<time>_run-<n>, where n = highest existing run number + 1."""
    runs_root.mkdir(parents=True, exist_ok=True)
    numbers = [int(m.group(1)) for p in runs_root.iterdir() if (m := re.search(r"_run-(\d+)$", p.name))]
    n = max(numbers, default=0) + 1
    run_dir = runs_root / f"{datetime.now():%Y-%m-%d_%H-%M-%S}_run-{n}"
    run_dir.mkdir()
    return run_dir


class RunRecorder:
    """Collects test results during the run and writes the JSON files at the end.

    plugin.py registers an instance of this class with pytest, so pytest calls the
    methods named pytest_... below automatically (same idea as hooks in plugin.py).
    """

    def __init__(self, run_dir: Path, info: dict) -> None:
        self.run_dir = run_dir
        self.info = info  # env, base_url, command line ...
        self.started = now_iso()
        self.tests: dict[str, dict] = {}  # key: test node id

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        """Called 3 times per test: setup, call, teardown (and again for each rerun)."""
        props = dict(report.user_properties)  # markers/browser, added in plugin.py
        test = self.tests.setdefault(
            report.nodeid,
            {
                "id": report.nodeid,
                "name": report.nodeid.split("::")[-1],
                "file": report.location[0],
                "browser": props.get("browser"),
                "markers": props.get("markers", []),
                "status": None,
                "duration": 0.0,
                "reruns": 0,
                "error": None,
            },
        )

        if report.outcome == "rerun":  # set by pytest-rerunfailures; another attempt follows
            test["reruns"] += 1
            test["status"], test["error"], test["duration"] = None, None, 0.0
            return

        test["duration"] = round(test["duration"] + report.duration, 3)

        if report.failed and test["status"] != "failed":  # keep the first real failure
            # A failure in setup/teardown (e.g. a fixture) is an "error", in the test body a "failed".
            test["status"] = "failed" if report.when == "call" else "error"
            test["error"] = short_error(report)
        elif report.skipped and test["status"] is None:
            test["status"] = "skipped"
            test["error"] = short_error(report)
        elif report.when == "call" and report.passed:
            test["status"] = "passed"

        if report.when == "teardown":
            log.info(
                "test finished",
                extra={"test": test["id"], "status": test["status"], "duration": test["duration"]},
            )

    def pytest_sessionfinish(self, session: pytest.Session, exitstatus: int) -> None:
        tests = list(self.tests.values())
        counts = {s: sum(t["status"] == s for t in tests) for s in ("passed", "failed", "error", "skipped")}
        executed = counts["passed"] + counts["failed"] + counts["error"]

        summary = {
            "run_id": self.run_dir.name,
            **self.info,
            "started": self.started,
            "finished": now_iso(),
            "duration": round(sum(t["duration"] for t in tests), 3),
            "total": len(tests),
            **counts,
            "flaky": sum(t["status"] == "passed" and t["reruns"] > 0 for t in tests),
            "pass_rate": round(100 * counts["passed"] / executed, 1) if executed else 0.0,
            "browsers": sorted({t["browser"] for t in tests if t["browser"]}),
            "exit_status": int(exitstatus),
        }

        write_json(self.run_dir / "results.json", tests)
        write_json(self.run_dir / "summary.json", summary)
        log.info("run finished", extra={"run_id": summary["run_id"], **counts})


def short_error(report: pytest.TestReport) -> str | None:
    """One-line reason, e.g. 'AssertionError: ...' or the skip reason."""
    if not report.longrepr:
        return None
    if isinstance(report.longrepr, tuple):  # skips: (file, line, reason)
        return str(report.longrepr[2])
    crash = getattr(report.longrepr, "reprcrash", None)
    return crash.message if crash else str(report.longrepr)[-2000:]


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
