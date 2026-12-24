from pathlib import Path

from qs_v2.ops import OperationsDesk, run_ops


def test_runtime_identities_fail_closed_and_research_cannot_approve(tmp_path: Path):
    desk = OperationsDesk(workdir=tmp_path)
    denied = desk.authorize("research", "approve")
    assert denied["allowed"] is False
    live = desk.authorize("execution", "live_order")
    assert live["allowed"] is False
    paper = desk.authorize("execution", "paper_fill")
    assert paper["allowed"] is True
    owner = desk.authorize("owner", "restore")
    assert owner["allowed"] is True


def test_suspend_recovery_and_independent_stop_stay_available(tmp_path: Path):
    desk = OperationsDesk(workdir=tmp_path)
    reliability = desk.reliability_drill()
    assert reliability["suspended"] is True
    assert reliability["new_exposure_blocked"] is True
    assert reliability["exit_owner_preserved"] is True
    assert reliability["recovered"] is True
    assert reliability["stale_writer_rejected"] is True
    assert reliability["stop_independent_of_model"] is True
    assert reliability["stale_feed"] == "unknown"


def test_run_ops_exports_security_restore_rollout_and_live_denial(tmp_path: Path):
    exported = run_ops(workdir=tmp_path)
    assert exported["mode"] == "simulation"
    assert exported["realCapital"] is False
    assert exported["targets"]["v2_hosts"] == ["CT209", "CT210"]
    assert exported["restore"]["ledger_independent_of_web"] is True
    assert exported["retirement"]["backup_restorable"] is True
    assert exported["live_path"]["allowed"] is False
    assert exported["security"]["research_approve"]["allowed"] is False
    assert exported["reliability"]["stale_writer_rejected"] is True
