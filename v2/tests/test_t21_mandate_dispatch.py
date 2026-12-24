from qs_v2.command import CommandDesk


def test_revoked_mandate_rejects_queued_intent_at_dispatch():
    desk = CommandDesk()
    desk.grant_mandate()
    queued = desk.queue(desk.propose("classic@1", "buy", "TEST-USD", "1", price="100.00"))
    desk.revoke_mandate()
    result = desk.dispatch(queued)
    assert result["allowed"] is False
    assert result["reason"] == "mandate_revoked"
    assert result["stage"] == "dispatch"


def test_expired_mandate_rejects_queued_intent_at_dispatch():
    desk = CommandDesk()
    desk.grant_mandate(expires_at="2026-12-24T13:00:01Z")
    queued = desk.queue(desk.propose("classic@1", "buy", "TEST-USD", "1", price="100.00"))
    desk.expire_mandate()
    result = desk.dispatch(queued)
    assert result["allowed"] is False
    assert result["reason"] in {"mandate_expired", "mandate_not_granted"}


def test_offline_model_and_stale_market_fail_closed():
    desk = CommandDesk()
    desk.grant_mandate()
    desk.set_model_online(False)
    offline = desk.arbitrate([desk.propose("classic@1", "buy", "TEST-USD", "1")])
    assert offline["allowed"] is False
    assert offline["veto"]["reason"] == "model_offline"
    desk.set_model_online(True)
    desk.set_market(False, as_of=None)
    stale = desk.arbitrate([desk.propose("classic@1", "buy", "TEST-USD", "1")])
    assert stale["allowed"] is False
    assert stale["veto"]["reason"] == "stale_market"


def test_emergency_stop_shows_cancel_position_and_residual_risk_separately():
    desk = CommandDesk()
    desk.grant_mandate()
    desk.enter_paper()
    filled = desk.dispatch(desk.propose("classic@1", "buy", "TEST-USD", "2", price="100.00"))
    assert filled["allowed"] is True
    queued = desk.queue(desk.propose("classic@1", "buy", "TEST-USD", "1", price="100.00"))
    stop = desk.stop()
    assert stop["stop"] is True
    assert stop["cancelled"][0]["id"] == queued["id"]
    assert stop["positions"]
    assert "exposure" in stop["residual_risk"]
    assert stop["protective_exits_allowed"] is True
    denied = desk.arbitrate([desk.propose("classic@1", "buy", "TEST-USD", "1")])
    assert denied["allowed"] is False
