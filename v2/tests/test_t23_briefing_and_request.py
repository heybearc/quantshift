from qs_v2.command import CommandDesk, run_command


def test_briefing_drills_to_evidence_and_treats_stale_feed_as_unknown():
    desk = CommandDesk()
    desk.grant_mandate()
    desk.set_market(False, as_of=None)
    briefing = desk.briefing()
    assert briefing["market_conditions"] == "unknown"
    assert briefing["market_conditions"] != "0"
    assert briefing["drill"]["candidate"] == "/labs/candidates/184"
    assert briefing["example_counts_labeled"] is True
    assert briefing["live_capital"] == "0.00"


def test_request_472_links_research_without_replacing_policy():
    desk = CommandDesk()
    desk.grant_mandate()
    request = desk.request_research_472()
    denial = desk.apply_labs_release()
    assert request["id"] == "472"
    assert request["outOfScope"] == ["Change active policy", "Adjust the mandate"]
    assert request["policy_replaced"] is False
    assert denial["allowed"] is False
    assert denial["policy_replaced"] is False


def test_command_export_keeps_candidate_184_blocked():
    exported = run_command()
    assert exported["candidate_184_command"]["allowed"] is False
    assert exported["live_access"]["allowed"] is False
    assert exported["realCapital"] is False
    assert exported["research_request"]["id"] == "472"
    assert exported["briefing"]["research_request"] == "472"
