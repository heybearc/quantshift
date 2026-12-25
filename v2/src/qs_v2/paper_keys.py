from __future__ import annotations

import os
from typing import Any


class BrokerPathRefused(RuntimeError):
    """Paper credentials may be present. Order placement stays closed."""


def paper_credentials_present() -> bool:
    return bool(os.getenv("CDP_API_KEY_NAME") and os.getenv("CDP_API_KEY_PRIVATE_KEY"))


def refuse_broker_orders() -> None:
    if os.getenv("QS_ENABLE_BROKER") or os.getenv("COINBASE_PLACE_ORDERS"):
        raise BrokerPathRefused("broker path refused")


def paper_key_status() -> dict[str, Any]:
    refuse_broker_orders()
    present = paper_credentials_present()
    return {
        "paper_credentials_present": present,
        "read_only": True,
        "broker": False,
        "realCapital": False,
        "orders": False,
    }
