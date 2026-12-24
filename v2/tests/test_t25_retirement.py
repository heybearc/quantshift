from pathlib import Path

from qs_v2.ops import OperationsDesk


def test_retirement_rehearsal_restores_backup_and_keeps_shared_services(tmp_path: Path):
    desk = OperationsDesk(workdir=tmp_path)
    result = desk.retirement_rehearsal()
    assert result["backup_restorable"] is True
    assert result["dirty_work_intact"] is True
    assert result["simultaneous_writers"] is False
    assert result["shared_service_deleted"] is False
    assert result["v1_hosts_started"] is False
    assert result["alerts"]["stale_feed"]["fired"] is True
    assert result["alerts"]["writer_conflict"]["fired"] is True
    assert result["alerts"]["restore_failed"]["fired"] is True
    assert result["runbook_tested"] is True
    assert all(step["done"] for step in result["runbook"])
