from qs_v2.ops import live_path_proof
from qs_v2.paper_keys import BrokerPathRefused, paper_key_status, refuse_broker_orders


def test_paper_credentials_do_not_open_a_broker(monkeypatch):
    monkeypatch.setenv("CDP_API_KEY_NAME", "organizations/example/apiKeys/example")
    monkeypatch.setenv("CDP_API_KEY_PRIVATE_KEY", "present")
    status = paper_key_status()
    assert status["paper_credentials_present"] is True
    assert status["broker"] is False
    assert status["orders"] is False
    assert status["realCapital"] is False
    proof = live_path_proof()
    assert proof["broker_called"] is False
    assert proof["live_orders"] is False


def test_broker_enable_flag_fails_closed(monkeypatch):
    monkeypatch.setenv("QS_ENABLE_BROKER", "1")
    try:
        refuse_broker_orders()
        raise AssertionError("broker flag should fail closed")
    except BrokerPathRefused:
        pass
