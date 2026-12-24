from qs_v2.governance import (
    GovernanceError,
    deny_forged_ui,
    deny_self_approval,
    prove_approval_binding,
    seed_registry,
)


def test_changed_artifact_invalidates_old_approval():
    proof = prove_approval_binding()
    assert proof["before"]["allowed"] is True
    for field in ("digest", "parameters", "tools", "model", "scope"):
        assert proof["mutations"][field]["allowed"] is False


def test_concurrent_reviews_keep_one_consistent_event_log():
    registry = seed_registry()
    result = registry.concurrent_reviews(
        "184",
        "1",
        {"actor": "reviewer-a", "outcome": "approve"},
        {"actor": "reviewer-b", "outcome": "reject"},
    )
    assert result["consistent"] is True
    assert result["review_count"] == 1
    assert result["conflict"] == "conflicting reviews fail closed"
    sequences = [event["sequence"] for event in registry.events]
    assert sequences == list(range(1, len(sequences) + 1))


def test_self_approval_and_forged_ui_are_denied():
    self_denied = deny_self_approval()
    forged = deny_forged_ui()
    assert self_denied["review"]["allowed"] is False
    assert self_denied["approve"]["allowed"] is False
    assert forged["allowed"] is False
    assert "forged UI" in forged["reason"]


def test_research_actor_cannot_validate_own_candidate():
    registry = seed_registry()
    try:
        registry.validate("184", "1", actor="labs-research", channel="labs")
        raised = False
    except GovernanceError:
        raised = True
    assert raised is True
