"""QuantShift R2 operating kernel. Labs stays broker-free. Command Paper is gated."""

from .app import OperatingApp
from .gates import gate_status

__all__ = ["OperatingApp", "gate_status"]
