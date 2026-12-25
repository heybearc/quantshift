from qs_v2.engine_perf import measure_engine_baseline


def test_engine_baseline_reports_labeled_timings():
    result = measure_engine_baseline(runs=20)
    assert result["runs"] == 20
    assert result["median_ms"] > 0
    assert result["p95_ms"] >= result["median_ms"]
    assert result["label"] == "2,000-run engine baseline"
    assert result["broker"] is False
    assert result["simulation"] is True
