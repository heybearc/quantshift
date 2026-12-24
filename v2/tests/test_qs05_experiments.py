import ast
from pathlib import Path

from qs_v2.experiments import (
    ARENA_PROVIDERS,
    SIX_BOOKS,
    ReadOnlyFeed,
    run_arena,
    run_equal_start,
    run_experiments,
    run_prospective_pilot,
)
from qs_v2.models import Quote
from qs_v2.clock import parse_time
from decimal import Decimal


def test_six_books_share_start_protocol_and_separate_ledgers():
    result = run_equal_start()
    assert result["equal_start"] is True
    assert result["separate_ledgers"] is True
    assert tuple(result["books"]) == SIX_BOOKS or set(result["books"]) == set(SIX_BOOKS)
    for name in SIX_BOOKS:
        book = result["books"][name]
        assert book["start_cash"] == "10000.00"
        assert book["protocol_id"] == result["protocol"]["id"]
        assert book["snapshot_id"] == result["protocol"]["snapshot_id"]
        assert book["venue"] == "coinbase"
        assert book["authority_conferred"] is False
    assert result["books"]["cash"]["score"]["closes"] == 0
    assert result["books"]["cash"]["score"]["net"] == "0.00"
    assert result["books"]["btc"]["positions"]
    assert result["books"]["architect"]["adaptive"] is False
    assert result["books"]["autonomous"]["adaptive"] is True
    assert result["classic_isolates_adaptation"] is False
    assert result["authority_conferred"] is False
    assert result["smaller_loss_is_still_a_loss"] is True
    assert result["primary_pair"]["authority_conferred"] is False


def test_arena_records_outage_costs_and_scripted_adapters_only():
    arena = run_arena()
    assert arena["paid_calls"] is False
    assert tuple(arena["providers"]) == ARENA_PROVIDERS
    timeout = arena["timeout"]
    assert timeout["provider"] == "gemini"
    assert timeout["available"] is False
    assert timeout["failures"]
    expensive = arena["expensive_winner"]
    local = next(row for row in arena["seed_1"] if row["provider"] == "local")
    assert expensive["provider"] == "grok"
    assert expensive["inference"] != "0.00"
    assert expensive["net"] == local["net"]
    assert expensive["net_after_inference"] != expensive["net"]
    assert expensive["budget_difference"] is True
    assert "gemini" not in arena["ranking_after_costs"]
    assert arena["unequal_resources_disclosed"] is True
    assert arena["authority_conferred"] is False
    assert "independent market evidence" in arena["variability"]["note"]
    for row in arena["seed_1"]:
        assert row["paid_connection"] is False
        assert row["start_cash"] == "10000.00"
        assert row["model_id"].startswith("scripted-")


def test_read_only_ingestion_blocks_future_quotes_and_orders():
    feed = ReadOnlyFeed()
    feed.set_clock("2026-12-21T10:00:00Z")
    visible = feed.ingest(
        Quote(
            symbol="TEST-USD",
            event_time=parse_time("2026-12-21T09:59:59Z"),
            receipt_time=parse_time("2026-12-21T09:59:59Z"),
            bid=Decimal("99.90"),
            ask=Decimal("100.00"),
        )
    )
    future = feed.ingest(
        Quote(
            symbol="TEST-USD",
            event_time=parse_time("2026-12-21T12:00:00Z"),
            receipt_time=parse_time("2026-12-21T12:00:00Z"),
            bid=Decimal("101.00"),
            ask=Decimal("101.10"),
        )
    )
    assert visible["allowed"] is True
    assert visible["read_only"] is True
    assert future["allowed"] is False
    assert future["reason"] == "future_quote"
    assert feed.submit_order("buy")["reason"] == "ingestion_cannot_order"
    source = Path(__file__).resolve().parents[1] / "src" / "qs_v2" / "experiments.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.append(node.module)
    banned = ("alpaca", "coinbase", "kraken", "ccxt", "broker")
    assert not any(any(token in name for token in banned) for name in imported)


def test_prospective_pilot_freezes_protocol_and_keeps_holdout_closed():
    pilot = run_prospective_pilot()
    enrollment = pilot["enrollment"]
    assert enrollment["frozen_before_enrollment"] is True
    assert enrollment["days"] == 30
    assert enrollment["manufactured_trades"] is False
    assert enrollment["holdout_open_during_selection"] is False
    assert pilot["holdout"]["allowed"] is False
    assert pilot["architect_revise"]["allowed"] is False
    assert pilot["autonomous_revise"]["effective"] == "subsequent_events"
    assert pilot["ingestion"]["order_attempt"]["allowed"] is False
    assert pilot["ingestion"]["future_quote"]["allowed"] is False
    assert pilot["trade_quota"] is None
    assert pilot["authority_conferred"] is False


def test_experiment_bundle_keeps_moonshot_off_the_equal_start_rank():
    bundle = run_experiments()
    names = [row["book"] for row in bundle["leaderboard"]["equal_start"]]
    assert "moonshot" not in names
    assert bundle["leaderboard"]["moonshot"]["best_only"] is False
    assert bundle["leaderboard"]["authority_conferred"] is False
    assert bundle["realCapital"] is False
