"""Runtime tests: results.json, summary.json and JSON logs (no browser needed)."""

import json

import pytest

SAMPLE_TESTS = """
import logging
import pytest

@pytest.mark.smoke
def test_pass():
    logging.getLogger("playwright_uiapi_core").info("password is supersecret123")

@pytest.mark.regression
def test_fail():
    assert 1 == 2

@pytest.mark.skip(reason="not ready")
def test_skip():
    pass
"""


@pytest.fixture
def run(pytester: pytest.Pytester):
    """Run the sample tests once in a temp project and return that project's folder."""
    pytester.makefile("", **{".env": "BASE_URL=https://example.com\nAPP_PASSWORD=supersecret123\n"})
    pytester.makepyfile(test_sample=SAMPLE_TESTS)
    result = pytester.runpytest_subprocess("--skip-health")
    result.assert_outcomes(passed=1, failed=1, skipped=1)
    return pytester.path


def test_s001_results_files_written(run) -> None:
    run_dirs = list((run / "runs").iterdir())
    assert len(run_dirs) == 1
    assert run_dirs[0].name.endswith("_run-1")

    results = {t["name"]: t for t in json.loads((run_dirs[0] / "results.json").read_text())}
    assert results["test_pass"]["status"] == "passed"
    assert results["test_pass"]["markers"] == ["smoke", "regression"]
    assert results["test_fail"]["status"] == "failed"
    assert "assert 1 == 2" in results["test_fail"]["error"]
    assert results["test_skip"]["status"] == "skipped"

    summary = json.loads((run_dirs[0] / "summary.json").read_text())
    assert summary["total"] == 3
    assert (summary["passed"], summary["failed"], summary["skipped"]) == (1, 1, 1)
    assert summary["pass_rate"] == 50.0
    assert summary["base_url"] == "https://example.com"


def test_s002_logs_are_json_with_secrets_masked(run) -> None:
    log_files = list((run / "logs").glob("*/run.log"))
    assert len(log_files) == 1
    text = log_files[0].read_text()
    assert "supersecret123" not in text

    lines = [json.loads(line) for line in text.splitlines()]
    messages = [line["message"] for line in lines]
    assert "run started" in messages and "run finished" in messages
    assert "password is ****" in messages
    assert "+" in lines[0]["timestamp"] or "-" in lines[0]["timestamp"][19:]  # has time zone


FLAKY_TEST = """
from pathlib import Path

def test_flaky():
    marker = Path("attempted.txt")
    if not marker.exists():
        marker.write_text("1")
        assert False, "first attempt fails"
"""


def test_s003_rerun_counts_as_flaky(pytester: pytest.Pytester) -> None:
    pytester.makepyfile(test_sample=FLAKY_TEST)
    result = pytester.runpytest_subprocess("--reruns", "1", "--skip-health")
    result.assert_outcomes(passed=1)

    run_dir = next((pytester.path / "runs").iterdir())
    [test] = json.loads((run_dir / "results.json").read_text())
    assert (test["status"], test["reruns"], test["error"]) == ("passed", 1, None)
    assert json.loads((run_dir / "summary.json").read_text())["flaky"] == 1
