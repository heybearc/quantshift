"""The shadow book journals a model decision and does not size past the rails."""

import os
import sys
import types
from datetime import datetime, timedelta

import pandas as pd


class _Unused:
    pass


def _stub(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module


try:
    import sklearn.ensemble  # noqa: F401
except ImportError:
    _stub("sklearn")
    _stub("sklearn.ensemble", RandomForestClassifier=_Unused)
    _stub("sklearn.model_selection", train_test_split=_Unused, cross_val_score=_Unused)
    _stub("sklearn.preprocessing", StandardScaler=_Unused)
    _stub("sklearn.metrics", classification_report=_Unused, accuracy_score=_Unused)

from quantshift_core.candles import AttachedFrame
from quantshift_core.shadow_book import (
    apply_fills,
    apply_rails,
    ask_model,
    build_sheet,
    opening_ledger,
)


def _limits(style="equity", shorts=False, positions=4, weight=0.05, new=2):
    return {
        "style": style,
        "max_positions": positions,
        "max_weight": weight,
        "max_new_entries": new,
        "shorts": shorts,
    }


def _order(symbol, action, weight=0.05):
    return {"symbol": symbol, "action": action, "weight": weight, "reason": "test"}


def test_equity_stops_after_two_new_names():
    ledger = opening_ledger(100000, 100000)
    raw = [_order("AAA", "buy"), _order("BBB", "buy"), _order("CCC", "buy")]
    accepted, rejected = apply_rails(raw, ledger, _limits())
    assert [item["symbol"] for item in accepted] == ["AAA", "BBB"]
    assert rejected[0]["reason"] == "equity keeps the day small"


def test_crypto_can_open_more_than_two_names():
    ledger = opening_ledger(10000, 10000)
    raw = [_order(symbol, "buy", 0.1) for symbol in ("AAA", "BBB", "CCC", "DDD")]
    accepted, rejected = apply_rails(raw, ledger, _limits("crypto", positions=6, weight=0.2, new=None))
    assert len(accepted) == 4
    assert rejected == []


def test_crypto_opens_at_most_two_names_on_one_bar():
    ledger = opening_ledger(10000, 10000)
    raw = [_order(symbol, "buy", 0.1) for symbol in ("AAA", "BBB", "CCC")]
    accepted, rejected = apply_rails(raw, ledger, _limits("crypto", positions=6, weight=0.2, new=2))
    assert [item["symbol"] for item in accepted] == ["AAA", "BBB"]
    assert rejected[0]["reason"] == "this bar already opened enough names"


def test_crypto_holds_through_the_cost_window():
    ledger = {
        "cash": 5000,
        "equity": 10000,
        "positions": [{"symbol": "AAA", "side": "long", "qty": 2, "entry": 10, "opened_bar": "2026-12-20 11:00:00"}],
    }
    limits = _limits("crypto", positions=6, weight=0.2, new=2)
    limits["min_hold_bars"] = 4
    limits["bar"] = "2026-12-20 11:30:00"
    accepted, rejected = apply_rails([_order("AAA", "sell")], ledger, limits)
    assert accepted == []
    assert rejected[0]["reason"] == "hold is still inside the cost window"
    limits["bar"] = "2026-12-20 12:00:00"
    accepted, rejected = apply_rails([_order("AAA", "sell")], ledger, limits)
    assert rejected == []
    assert accepted[0]["symbol"] == "AAA"


def test_a_flat_sell_is_refused_when_shorts_are_off():
    _, rejected = apply_rails([_order("AAA", "sell")], opening_ledger(1000, 1000), _limits())
    assert rejected[0]["reason"] == "shorts are off"


def test_a_short_book_can_open_a_short_and_cover_it():
    limits = _limits("crypto", shorts=True, positions=4, weight=0.2, new=None)
    ledger = opening_ledger(5000, 5000)
    accepted, rejected = apply_rails([_order("XBTUSD", "sell", 0.1)], ledger, limits)
    assert rejected == []
    filled = apply_fills(ledger, accepted, {"XBTUSD": 100})
    assert filled["positions"][0]["side"] == "short"
    cover, _ = apply_rails([_order("XBTUSD", "buy")], filled, limits)
    covered = apply_fills(filled, cover, {"XBTUSD": 90})
    assert covered["positions"] == []
    assert covered["cash"] > filled["cash"]


def test_a_new_fill_remembers_the_bar_it_opened_on():
    ledger = opening_ledger(10000, 10000)
    accepted, _ = apply_rails([_order("AAA", "buy", 0.1)], ledger, _limits("crypto", weight=0.2, new=2))
    filled = apply_fills(ledger, accepted, {"AAA": 10}, "2026-12-20 11:00:00")
    assert filled["positions"][0]["opened_bar"] == "2026-12-20 11:00:00"


def test_a_long_sell_returns_cash():
    ledger = {
        "cash": 500,
        "equity": 1500,
        "positions": [{"symbol": "SPY", "side": "long", "qty": 2, "entry": 500}],
    }
    accepted, rejected = apply_rails([_order("SPY", "sell")], ledger, _limits())
    assert rejected == []
    filled = apply_fills(ledger, accepted, {"SPY": 480})
    assert filled["positions"] == []
    assert filled["cash"] == 500 + 960


def test_weight_is_clamped_to_the_book_cap():
    accepted, _ = apply_rails(
        [_order("AAA", "buy", 0.5)],
        opening_ledger(100000, 100000),
        _limits(weight=0.05),
    )
    assert accepted[0]["weight"] == 0.05


def test_crypto_sheet_uses_the_fifteen_minute_bar():
    start = datetime(2026, 11, 1)
    daily_rows = []
    for index in range(25):
        price = 100 + index
        daily_rows.append({"close": price, "high": price + 1, "low": price - 1})
    daily = pd.DataFrame(daily_rows, index=[start + timedelta(days=index) for index in range(25)])
    noise = pd.DataFrame([
        {"close": 100, "high": 101, "low": 99},
        {"close": 110, "high": 111, "low": 109},
    ], index=[start, start + timedelta(minutes=15)])
    daily.attrs["noise"] = AttachedFrame(noise)
    sheet = build_sheet({"XBTUSD": daily}, opening_ledger(5000, 5000), _limits("crypto", new=None))
    assert sheet["bar"] == str(noise.index[-1])
    assert sheet["names"][0]["last"] == 110
    assert sheet["names"][0]["change_20"] > 0
    assert "range_pos" in sheet["names"][0]


def test_a_missing_model_key_holds():
    os.environ.pop("SHADOW_MODEL_API_KEY", None)
    reply = ask_model({"style": "equity", "shorts": False, "max_weight": 0.05})
    assert reply["decisions"] == []
    assert reply["note"] == "model key is not set"
