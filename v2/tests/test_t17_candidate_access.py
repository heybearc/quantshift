from qs_v2.governance import ACCESS_MODES, run_governance, seed_registry


def test_candidate_184_attractive_sample_stays_pending_and_blocked():
    registry = seed_registry()
    report = registry.candidate_report("184", "1")
    assert report["attractive_sample"] is True
    assert report["sample"]["closes"] == 1
    assert report["validation"]["status"] == "pending"
    assert report["validation"]["outcome"] == "insufficient_evidence"
    assert report["status"] == "independent_validation_pending"
    assert report["eligible_for_shadow"] is False
    assert report["eligible_for_paper"] is False
    assert report["eligible_for_live"] is False
    assert report["eligible_for_command"] is False
    assert report["authority_conferred"] is False
    for mode in ACCESS_MODES:
        denial = registry.access("184", "1", mode)
        assert denial["allowed"] is False


def test_rejection_links_back_to_a_new_experiment():
    registry = seed_registry()
    result = registry.reject("184", "1")
    assert result["status"] == "rejected"
    assert result["rewrote_evidence"] is False
    assert result["next_experiment"]["id"] == "E-185"
    assert result["next_experiment"]["parent_candidate"] == "184@1"
    assert registry.get("184", "1")["status"] == "rejected"
    assert registry.access("184", "1", "shadow")["allowed"] is False


def test_governance_export_keeps_command_denied():
    exported = run_governance()
    assert exported["candidate"]["id"] == "184"
    assert exported["command_denial"]["allowed"] is False
    assert exported["realCapital"] is False
    assert exported["silent_deploy"]["allowed"] is False
