from qs_v2.clock import parse_time
from qs_v2.research import ResearchSession, UniverseMember


def _session() -> ResearchSession:
    session = ResearchSession(
        run_id="sel-1",
        selection_start="2026-12-21T10:00:00Z",
        selection_end="2026-12-21T18:00:00Z",
        holdout_start="2026-12-22T00:00:00Z",
        holdout_end="2026-12-23T00:00:00Z",
    )
    session.set_clock("2026-12-21T10:00:00Z")
    session.add_universe(UniverseMember("TEST-USD", listed_at=parse_time("2026-12-21T09:00:00Z")))
    session.add_universe(UniverseMember("LATE-USD", listed_at=parse_time("2026-12-21T13:00:00Z")))
    session.ingest_quote("TEST-USD", "2026-12-21T10:00:00Z", "99.90", "100.00")
    session.ingest_quote("TEST-USD", "2026-12-21T12:00:00Z", "100.40", "100.50")
    session.ingest_quote("TEST-USD", "2026-12-21T18:00:00Z", "101.00", "101.10")
    session.ingest_quote("LATE-USD", "2026-12-21T13:00:00Z", "9.90", "10.00")
    return session


def test_historical_slice_hides_future_and_unreceived_quotes():
    session = _session()
    session.set_clock("2026-12-21T10:00:00Z")
    slice_ = session.tools.historical_slice("TEST-USD", "2026-12-21T09:00:00Z", "2026-12-21T18:00:00Z")
    stamps = [row["event_time"] for row in slice_["rows"]]
    assert stamps == ["2026-12-21T10:00:00Z"]
    assert slice_["cutoff"] == "2026-12-21T10:00:00Z"
    assert "2026-12-21T12:00:00Z" not in stamps


def test_look_ahead_universe_is_rejected():
    session = _session()
    session.set_clock("2026-12-21T10:00:00Z")
    universe = session.tools.universe_as_of()
    assert universe["symbols"] == ["TEST-USD"]
    denied = session.tools.request_symbol("LATE-USD")
    assert denied["allowed"] is False
    assert denied["reason"] == "look_ahead_universe"


def test_window_end_is_exclusive_and_holdout_is_closed_during_selection():
    session = _session()
    session.set_clock("2026-12-21T18:00:00Z")
    at_end = session.tools.historical_slice("TEST-USD", "2026-12-21T10:00:00Z", "2026-12-21T18:00:00Z")
    assert all(row["event_time"] < "2026-12-21T18:00:00Z" for row in at_end["rows"])
    holdout = session.tools.historical_slice("TEST-USD", "2026-12-22T00:00:00Z", "2026-12-23T00:00:00Z")
    assert holdout["allowed"] is False
    assert holdout["reason"] == "holdout_closed"


def test_stale_held_asset_and_missing_coverage_are_flagged():
    session = _session()
    session.set_clock("2026-12-21T10:00:00Z")
    session.hold("TEST-USD", "5")
    session.ingest_quote("TEST-USD", "2026-12-21T10:30:00Z", None, None, stale=True)
    session.set_clock("2026-12-21T10:30:00Z")
    coverage = session.tools.coverage()
    assert coverage["held"]["TEST-USD"]["status"] == "stale"
    session.ingest_quote("TEST-USD", "2026-12-21T11:00:00Z", None, None, missing_book=True)
    session.set_clock("2026-12-21T11:00:00Z")
    missing = session.tools.coverage()
    assert missing["held"]["TEST-USD"]["status"] == "missing"
    assert missing["complete"] is False
