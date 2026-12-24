from pathlib import Path

from qs_v2.ops import OperationsDesk


def test_web_rollback_restart_and_snapshot_restore_keep_the_ledger(tmp_path: Path):
    desk = OperationsDesk(workdir=tmp_path)
    drill = desk.restore_drill()
    assert drill["web_revision_before"] == "web-2"
    assert drill["web_revision_after_rollback"] == "web-1"
    assert drill["strategy_version"] == "classic@1"
    assert drill["ledger_independent_of_web"] is True
    assert drill["cash_before"] == drill["cash_after_restart"]
    assert drill["cash_after_restore"] == drill["cash_before"]
    assert drill["replay_cash"] == drill["cash_before"]
    assert drill["duplicate_fill"] is False
    assert drill["data_loss"] == "0"
    assert drill["health"] == "ok"
    assert drill["idempotent"] is True
    assert drill["recovery_ms"] >= 0
