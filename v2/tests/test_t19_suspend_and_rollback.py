from qs_v2.governance import seed_registry


def test_suspend_pauses_entries_reconciles_and_keeps_exit_owner():
    registry = seed_registry()
    before = registry.operating_snapshot()
    assert before["positions"]
    assert before["pending"]
    assert before["paused"] is False
    result = registry.suspend(reason="degraded")
    after = registry.operating_snapshot()
    assert result["paused"] is True
    assert result["operator"] == "owner"
    assert after["paused"] is True
    assert after["health"] == "suspended"
    assert after["pending"] == []
    assert after["positions"]
    assert after["exit_owner"] == before["exit_owner"]
    assert result["new_exposure"]["outcome"] == "rejected"
    assert result["new_exposure"]["reason"] == "new_exposure_paused"
    sell = registry.submit_operating("sell", "protect-exit", quantity="5")
    assert sell["outcome"] == "accepted"
    assert result["challenger_deploy"]["allowed"] is False
    assert after["challenger_installed"] is False


def test_recovery_requires_health_and_scoped_approval():
    registry = seed_registry()
    registry.suspend()
    recovered = registry.recover()
    assert recovered["paused"] is False
    assert recovered["health"] == "ok"
    assert recovered["operator"] == "owner"
    buy = registry.submit_operating("buy", "resume-buy", quantity="1")
    assert buy["outcome"] == "accepted"


def test_challenger_cannot_silently_replace_champion_and_rollback_restores_target():
    registry = seed_registry()
    comparison = registry.compare_champion_challenger()
    assert comparison["challenger_ahead"] is True
    assert comparison["challenger_suitable"] is False
    assert comparison["authority_conferred"] is False
    denied = registry.deploy_challenger(silent=True)
    assert denied["allowed"] is False
    assert registry.champion_id == "classic@1"
    registry.validate(
        "184",
        "1",
        evidence={"closes": 120, "profit_factor": 1.8, "holdout_open": True, "expectancy": "0.20"},
    )
    registry.review("184", "1", "reviewer-b", "approve")
    registry.approve("184", "1")
    registry.install_champion("184", "1")
    assert registry.champion_id == "184@1"
    assert registry.rollback_target == "classic@1"
    rolled = registry.rollback()
    assert rolled["champion"] == "classic@1"
    assert rolled["challenger_installed"] is False
    assert rolled["history_preserved"] is True
    assert registry.components["184@1"]["installed"] is False
