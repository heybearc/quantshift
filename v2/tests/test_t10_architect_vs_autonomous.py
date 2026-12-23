from qs_v2.demo import run_research_pair


def test_architect_and_autonomous_share_enrollment_and_only_adaptive_revises():
    pair = run_research_pair()
    architect = pair["architect"]
    autonomous = pair["autonomous"]
    assert architect["initial_policy"] == autonomous["initial_policy"]
    assert architect["initial_policy"]["author"] == "ai-scripted"
    assert architect["snapshot_id"] == autonomous["snapshot_id"]
    assert architect["budget"]["version"] == autonomous["budget"]["version"]
    assert architect["budget"]["calls"] == autonomous["budget"]["calls"]
    assert architect["model"] == autonomous["model"]
    assert architect["execution"] == autonomous["execution"]
    assert architect["policy_version"] == architect["initial_policy"]["version"]
    assert autonomous["revisions"]
    assert autonomous["policy_version"] != architect["policy_version"]
    assert architect["revisions"] == []
    assert pair["paired"]["authority_conferred"] is False


def test_sibling_memories_cannot_leak():
    pair = run_research_pair()
    architect_notes = pair["architect"]["memory"]
    autonomous_notes = pair["autonomous"]["memory"]
    assert architect_notes
    assert autonomous_notes
    assert all("autonomous-only" not in note["text"] for note in architect_notes)
    assert all("architect-only" not in note["text"] for note in autonomous_notes)
    leaked = pair["architect_read_sibling"]
    assert leaked["allowed"] is False
    assert leaked["reason"] == "sibling_memory"


def test_policy_genealogy_records_parent_and_keeps_prior_cash():
    pair = run_research_pair()
    genealogy = pair["autonomous"]["genealogy"]
    assert genealogy[0]["parent"] is None
    assert genealogy[-1]["parent"] == genealogy[0]["version"]
    revision = pair["autonomous"]["revision_event"]
    assert revision["cash_before"] == revision["cash_after"]
    assert revision["effective"] == "subsequent_events"
