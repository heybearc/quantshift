from qs_v2.command import CommandDesk


def test_correlated_buys_net_and_keep_attribution():
    desk = CommandDesk()
    desk.grant_mandate()
    result = desk.arbitrate(
        [
            desk.propose("classic@1", "buy", "TEST-USD", "6", price="100.00"),
            desk.propose("momentum@1", "buy", "TEST-USD", "6", price="100.00"),
        ]
    )
    assert result["allowed"] is True
    assert len(result["nets"]) == 1
    assert result["nets"][0]["action"] == "buy"
    assert result["nets"][0]["quantity"] == "12"
    assert {item["strategy"] for item in result["nets"][0]["sources"]} == {"classic@1", "momentum@1"}


def test_opposite_orders_net_to_hold_and_include_open_orders():
    desk = CommandDesk()
    desk.grant_mandate()
    desk.open_orders.append({"id": "open-1", "symbol": "TEST-USD", "quantity": "1", "side": "buy"})
    result = desk.arbitrate(
        [
            desk.propose("classic@1", "buy", "TEST-USD", "5", price="100.00"),
            desk.propose("momentum@1", "sell", "TEST-USD", "5", price="100.00"),
        ]
    )
    assert result["nets"][0]["action"] == "hold"
    assert result["nets"][0]["quantity"] == "0"
    assert result["open_orders"][0]["id"] == "open-1"
    assert result["nets"][0]["open_orders_included"] is True


def test_independent_veto_overrides_allocator_on_portfolio_cap():
    desk = CommandDesk()
    desk.grant_mandate()
    result = desk.arbitrate(
        [
            desk.propose("classic@1", "buy", "TEST-USD", "50", price="100.00"),
            desk.propose("momentum@1", "buy", "TEST-USD", "50", price="100.00"),
        ]
    )
    assert result["allowed"] is False
    assert result["allocator_overridden"] is True
    assert result["veto"]["by"] == "risk"
    assert result["veto"]["reason"] in {"portfolio_cap", "per_position_cap", "insufficient_cash"}


def test_unvalidated_candidate_cannot_enter_the_net():
    desk = CommandDesk()
    desk.grant_mandate()
    result = desk.arbitrate([desk.propose("184@1", "buy", "TEST-USD", "1")])
    assert result["proposals"][0]["eligible"] is False
    assert result["nets"] == []
