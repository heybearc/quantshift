from qs_v2.command import prove_isolation


def test_research_and_shadow_cannot_reach_brokers_tables_or_new_books():
    proof = prove_isolation()
    assert proof["blocked_imports"] == []
    for attempt in proof["attempts"].values():
        assert attempt["allowed"] is False
        assert attempt["broker_called"] is False
        assert attempt["credentials_used"] is False
    assert proof["credentials_in_export"] is False
    assert proof["realCapital"] is False
