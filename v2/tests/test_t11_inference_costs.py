from qs_v2.demo import run_research_pair


def test_provider_outage_and_inference_cost_stay_visible():
    pair = run_research_pair()
    costs = pair["costs"]
    assert costs["failed_calls"] >= 1
    assert costs["failures"]
    assert costs["failures"][0]["outcome"] in {"timeout", "provider_outage"}
    assert costs["latency_ms"] > 0
    assert costs["inference"] != "0.00"
    assert costs["gross"] != costs["net"]
    assert costs["net_after_inference"] != costs["net"]
    assert costs["budget_label"]
    architect = pair["architect"]["costs"]
    autonomous = pair["autonomous"]["costs"]
    assert architect["budget_version"] == autonomous["budget_version"]
    if architect["calls"] != autonomous["calls"]:
        assert pair["costs"]["budget_difference"] is True
