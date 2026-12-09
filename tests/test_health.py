"""Runtime tests for the health check before a run."""

import pytest

SAMPLE_TEST = "def test_ok():\n    pass\n"


def run_with_base_url(pytester: pytest.Pytester, base_url: str, *args: str):
    pytester.makefile("", **{".env": f"BASE_URL={base_url}\n"})
    pytester.makepyfile(test_sample=SAMPLE_TEST)
    return pytester.runpytest_subprocess(*args)


def test_s005_health_ok_runs_tests(pytester: pytest.Pytester, local_app) -> None:
    result = run_with_base_url(pytester, local_app.url)
    result.assert_outcomes(passed=1)


def test_s006_app_down_stops_run(pytester: pytest.Pytester, local_app) -> None:
    result = run_with_base_url(pytester, f"{local_app.url}/down")
    assert result.ret == 3
    result.stderr.fnmatch_lines(["*Health check failed:*/down is down (status 503)*"])


def test_s007_unreachable_app_stops_run(pytester: pytest.Pytester) -> None:
    result = run_with_base_url(pytester, "http://127.0.0.1:9")  # port 9: nothing listens there
    assert result.ret == 3
    result.stderr.fnmatch_lines(["*Health check failed:*127.0.0.1:9 is unreachable*"])


def test_s008_skip_health(pytester: pytest.Pytester) -> None:
    result = run_with_base_url(pytester, "http://127.0.0.1:9", "--skip-health")
    result.assert_outcomes(passed=1)
