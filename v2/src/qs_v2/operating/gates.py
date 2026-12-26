from __future__ import annotations

import os
from typing import Any


GATE_NAMES = (
    "broker_connect",
    "paper_orders",
    "unattended_pilot",
    "customer_access",
    "paid_services",
    "real_capital",
)

ENV_KEYS = {
    "broker_connect": "QS_GATE_BROKER_CONNECT",
    "paper_orders": "QS_GATE_PAPER_ORDERS",
    "unattended_pilot": "QS_GATE_UNATTENDED_PILOT",
    "customer_access": "QS_GATE_CUSTOMER_ACCESS",
    "paid_services": "QS_GATE_PAID_SERVICES",
    "real_capital": "QS_GATE_REAL_CAPITAL",
}


def _enabled(name: str) -> bool:
    if name == "real_capital":
        return False
    return os.getenv(ENV_KEYS[name], "").strip() in {"1", "true", "TRUE", "yes"}


def gate_status() -> dict[str, Any]:
    gates = {name: _enabled(name) for name in GATE_NAMES}
    gates["real_capital"] = False
    return {
        "gates": gates,
        "paper_only": True,
        "live_endpoint_allowed": False,
        "qs09": False,
        "reason": "R2 build keeps external activation disabled until a later owner approval.",
    }


def require_gate(name: str) -> dict[str, Any] | None:
    status = gate_status()
    if name == "real_capital" or not status["gates"].get(name):
        return {
            "allowed": False,
            "reason": f"{name}_gate_disabled",
            "gates": status["gates"],
        }
    return None
