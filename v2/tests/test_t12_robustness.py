from qs_v2.evaluate import robustness_report
from qs_v2.demo import run_research_pair


def test_lucky_trade_smaller_loss_and_ranking_cannot_authorize():
    pair = run_research_pair()
    report = robustness_report(pair)
    assert report["concentration"]["top_trade_share"] is not None
    assert report["without_top_trade"]["net"] != report["net"]
    assert report["cash_comparison"]["cash_net"] == "0.00"
    assert report["smaller_loss_is_still_a_loss"] is True
    assert report["double_cost"]["net"] != report["net"]
    assert report["authority_conferred"] is False
    assert report["ranking_confers_authority"] is False
