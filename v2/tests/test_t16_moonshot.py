from qs_v2.experiments import reject_moonshot_restart, run_moonshot


def test_moonshot_keeps_every_scheduled_session_and_true_deadline():
    result = run_moonshot()
    kinds = [session["kind"] for session in result["sessions"]]
    assert kinds == ["win", "loss", "no_trade", "zero", "timeout"]
    assert result["kept_every_session"] is True
    assert result["best_only"] is False
    assert result["headline_session"] is None
    assert result["session_count"] == 5
    for session, scheduled in zip(result["sessions"], result["sessions"]):
        assert session["deadline"] == session["scheduled_end"]
        assert session["start_massaged"] is False
        assert session["restarted"] is False
        assert session["start_cash"] == "120.00"
        assert session["timezone"] == "UTC"
    distribution = result["distribution"]
    assert distribution["best_session"]
    assert distribution["worst_session"]
    assert distribution["median_net"]
    assert distribution["no_trade_sessions"] == 1
    assert distribution["bankruptcies"] >= 1
    assert 0 <= distribution["fraction_profitable"] <= 1
    assert result["replay_accelerates_information"] is False
    assert result["authority_conferred"] is False


def test_moonshot_rejects_reset_and_start_massage():
    locked = reject_moonshot_restart("ms-win", "2026-12-21T00:05:00Z")
    reset = reject_moonshot_restart("ms-win", "2026-12-21T00:00:00Z")
    assert locked["allowed"] is False
    assert locked["reason"] == "start_time_locked"
    assert reset["allowed"] is False
    assert reset["reason"] == "no_intrarun_reset"


def test_moonshot_outcomes_are_distinct():
    result = run_moonshot()
    by_kind = {session["kind"]: session for session in result["sessions"]}
    assert by_kind["win"]["score"]["closes"] >= 1
    assert by_kind["loss"]["score"]["closes"] >= 1
    assert by_kind["no_trade"]["score"]["closes"] == 0
    assert by_kind["timeout"]["outcome"] == "timeout"
    assert by_kind["win"]["net"] != by_kind["loss"]["net"]
    assert float(by_kind["zero"]["ending_equity"]) < 2
    assert float(by_kind["win"]["ending_equity"]) > 120
    assert float(by_kind["loss"]["ending_equity"]) < 120
