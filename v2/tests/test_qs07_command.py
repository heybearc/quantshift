from qs_v2.command import CommandDesk, prove_mandate_binding, run_command


def test_draft_mandate_is_default_deny_and_live_capital_stays_zero():
    desk = CommandDesk()
    exported = desk.export()
    assert exported["mandate"]["state"] == "draft"
    assert exported["mandate"]["defaultDecision"] == "deny"
    assert exported["mandate"]["maxLiveCapital"] == "0.00"
    denied = desk.arbitrate([desk.propose("classic@1", "buy", "TEST-USD", "1")])
    assert denied["allowed"] is False


def test_changed_artifact_invalidates_command_mandate_binding():
    proof = prove_mandate_binding()
    assert proof["before"]["allowed"] is True
    for field in ("digest", "parameters", "tools", "model", "scope", "version"):
        assert proof["mutations"][field]["allowed"] is False


def test_shadow_records_a_hypothetical_decision_before_paper():
    desk = CommandDesk()
    desk.grant_mandate()
    shadow = desk.dispatch(desk.propose("classic@1", "buy", "TEST-USD", "2", price="100.00"))
    assert shadow["mode"] == "shadow"
    assert shadow["hypothetical"] is True
    assert shadow["fill"] is None
    assert shadow["cash"] == "10000.00"
    desk.enter_paper()
    paper = desk.dispatch(desk.propose("classic@1", "buy", "TEST-USD", "2", price="100.00"))
    assert paper["mode"] == "paper"
    assert paper["hypothetical"] is False


def test_run_command_exports_arbitration_briefing_and_isolation():
    exported = run_command()
    assert exported["arbitration"]["correlated"]["nets"][0]["quantity"] == "12"
    assert exported["arbitration"]["opposite"]["nets"][0]["action"] == "hold"
    assert exported["arbitration"]["capped"]["allowed"] is False
    assert exported["shadow"]["hypothetical"] is True
    assert exported["paper"]["mode"] == "paper"
    assert exported["revocation"]["dispatch"]["allowed"] is False
    assert exported["isolation"]["blocked_imports"] == []
    assert exported["binding"]["before"] is True
