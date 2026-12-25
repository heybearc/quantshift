from __future__ import annotations

import json
import statistics
import time
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from .engine import Engine
from .models import DecisionRequest, Quote
from .store import MemoryStore

RUNS = 2000
START = datetime(2026, 12, 21, 10, 0, 0, tzinfo=timezone.utc)


def _quote(index: int) -> Quote:
    stamp = START + timedelta(seconds=index)
    bid = Decimal("100.00") + Decimal(index % 7) / Decimal("100")
    ask = bid + Decimal("0.10")
    return Quote(
        symbol="TEST-USD",
        event_time=stamp,
        receipt_time=stamp,
        bid=bid,
        ask=ask,
    )


def measure_engine_baseline(runs: int = RUNS) -> dict[str, Any]:
    samples_ms: list[float] = []
    for index in range(runs):
        engine = Engine(
            book_id=f"perf-{index}",
            venue="coinbase",
            per_side_bps=60,
            max_quote_age_seconds=3600,
            store=MemoryStore(),
        )
        quote = _quote(index)
        started = time.perf_counter()
        engine.set_clock(quote.receipt_time)
        engine.ingest(quote)
        engine.submit(
            DecisionRequest(
                decision_id=f"perf-{index}",
                symbol="TEST-USD",
                action="buy",
                quantity=Decimal("1"),
                decided_at=quote.receipt_time,
                completed_at=quote.receipt_time + timedelta(seconds=1),
                reason="engine performance baseline",
            )
        )
        samples_ms.append((time.perf_counter() - started) * 1000)
    ordered = sorted(samples_ms)
    p95_index = min(len(ordered) - 1, max(0, int(round(0.95 * (len(ordered) - 1)))))
    return {
        "runs": runs,
        "median_ms": round(statistics.median(samples_ms), 3),
        "p95_ms": round(ordered[p95_index], 3),
        "min_ms": round(ordered[0], 3),
        "max_ms": round(ordered[-1], 3),
        "unit": "ms_per_run",
        "label": "2,000-run engine baseline",
        "simulation": True,
        "broker": False,
    }


def main() -> None:
    print(json.dumps(measure_engine_baseline(), default=str))


if __name__ == "__main__":
    main()
