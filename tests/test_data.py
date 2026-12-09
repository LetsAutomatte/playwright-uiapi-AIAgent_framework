"""Runtime tests for data loading, unique values, cleanup and retention."""

import os
import time

import pytest

from playwright_uiapi_core.data import read_data_file, unique
from playwright_uiapi_core.retention import remove_old_files


def test_s009_read_yaml_json_and_env_override(tmp_path) -> None:
    (tmp_path / "staging").mkdir()
    (tmp_path / "products.yaml").write_text("search: hammer\n")
    (tmp_path / "staging" / "products.yaml").write_text("search: pliers\n")
    (tmp_path / "users.json").write_text('{"name": "Jane"}')

    assert read_data_file(tmp_path, "products") == {"search": "hammer"}
    assert read_data_file(tmp_path, "products", env="staging") == {"search": "pliers"}
    assert read_data_file(tmp_path, "users", env="staging") == {"name": "Jane"}  # falls back
    with pytest.raises(FileNotFoundError):
        read_data_file(tmp_path, "missing")


def test_s010_unique_values_differ() -> None:
    assert unique("user") != unique("user")
    assert unique("user").startswith("user-")


SAMPLE_CLEANUP_TESTS = """
order = []

def test_register(cleanup):
    cleanup(lambda: order.append("first registered"))
    cleanup(lambda: 1 / 0)                        # a failing step must not stop the others
    cleanup(lambda: order.append("last registered"))

def test_check_order():
    assert order == ["last registered", "first registered"]
"""


def test_s011_cleanup_runs_after_test(pytester: pytest.Pytester) -> None:
    pytester.makepyfile(test_sample=SAMPLE_CLEANUP_TESTS)
    result = pytester.runpytest_subprocess("--skip-health")
    result.assert_outcomes(passed=2)
    log_text = next((pytester.path / "logs").glob("*/run.log")).read_text()
    assert "cleanup step failed" in log_text


def make_old(path) -> None:
    old = time.time() - 40 * 24 * 3600  # 40 days ago
    os.utime(path, (old, old))


def test_s012_retention_deletes_old_logs_and_reports_keeps_summaries(tmp_path) -> None:
    (tmp_path / "logs" / "2020-01-01").mkdir(parents=True)
    (tmp_path / "logs" / "2020-01-01" / "run.log").write_text("old")
    today_log = tmp_path / "logs" / time.strftime("%Y-%m-%d")
    today_log.mkdir()

    (tmp_path / "reports").mkdir()
    old_report, new_report = tmp_path / "reports" / "old.html", tmp_path / "reports" / "new.html"
    old_report.write_text("old")
    new_report.write_text("new")
    make_old(old_report)

    run = tmp_path / "runs" / "2020-01-01_10-00-00_run-1"
    run.mkdir(parents=True)
    for name in ("summary.json", "results.json", "trace.zip"):
        (run / name).write_text("x")
        make_old(run / name)

    remove_old_files(tmp_path, days=30)

    assert not (tmp_path / "logs" / "2020-01-01").exists()
    assert today_log.exists()
    assert not old_report.exists() and new_report.exists()
    assert (run / "summary.json").exists() and (run / "results.json").exists()
    assert not (run / "trace.zip").exists()
