from qs_v2.ops import live_path_proof


def test_present_scope_has_no_enabled_live_path():
    proof = live_path_proof()
    assert proof["live_mode"] is False
    assert proof["max_live_capital"] == "0.00"
    assert proof["live_orders"] is False
    assert proof["broker_called"] is False
    assert proof["blocked_imports"] == []
    assert proof["ci_authorizes_capital"] is False
    assert proof["execution_identity_live"] is False
    assert proof["allowed"] is False
    assert proof["reason"] == "live_path_disabled"
