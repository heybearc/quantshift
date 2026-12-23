from qs_v2.demo import run_accounting


def test_replay_cursor_cash_matches_event_history():
    snap = run_accounting("coinbase")
    cash = "10000.00"
    for event in snap["events"]:
        if event.get("cash"):
            cash = event["cash"]
        visible = [item for item in snap["events"] if item["sequence"] <= event["sequence"]]
        last_cash = "10000.00"
        for item in visible:
            if item.get("cash"):
                last_cash = item["cash"]
        assert last_cash == cash
    assert cash == "9998.97"
