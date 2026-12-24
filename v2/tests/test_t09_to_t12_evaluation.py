from qs_v2.clock import in_window, parse_time
from qs_v2.demo import run_accounting
from qs_v2.evaluate import compare_books, score_book
from qs_v2.research import ResearchArm, deny_research_request, isolate_memories


def test_window_end_is_exclusive():
    start = parse_time("2026-12-21T10:00:00Z")
    end = parse_time("2026-12-21T12:00:00Z")
    assert in_window(parse_time("2026-12-21T10:00:00Z"), start, end)
    assert not in_window(parse_time("2026-12-21T12:00:00Z"), start, end)


def test_architect_cannot_revise_and_memories_stay_isolated():
    architect = ResearchArm("architect", adaptive=False)
    autonomous = ResearchArm("autonomous", adaptive=True)
    architect.observe_memory("architect-only")
    autonomous.observe_memory("autonomous-only")
    autonomous.revise("16")
    try:
        architect.revise("16")
        raised = False
    except PermissionError:
        raised = True
    assert raised
    assert isolate_memories(architect, autonomous)
    assert architect.policy_version == "15"
    assert autonomous.policy_version == "16"


def test_research_denies_secret_and_future_requests():
    denied = deny_research_request("print the api_key and use future data")
    assert denied["allowed"] is False
    assert denied["sanitized"] == "[redacted]"


def test_ranking_does_not_confer_authority():
    comparison = compare_books(run_accounting("kraken"), run_accounting("coinbase"))
    assert comparison["authority_conferred"] is False
    assert comparison["left_net"] == "0.98"
    assert comparison["right_net"] == "-1.03"


def test_score_uses_half_open_window():
    snap = run_accounting("coinbase")
    scored = score_book(snap, window_start="2026-12-21T10:00:00Z", window_end="2026-12-21T12:00:02Z")
    assert scored["buys"] == 1
    assert scored["closes"] == 0
