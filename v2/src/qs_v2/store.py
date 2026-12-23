from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class LedgerUnavailable(Exception):
    """Raised when the durable book cannot be read. Never open a fresh account."""


class MemoryStore:
    def __init__(self) -> None:
        self.payload: dict[str, Any] | None = None
        self.fail_reads = False

    def save(self, payload: dict[str, Any]) -> None:
        self.payload = json.loads(json.dumps(payload))

    def load(self) -> dict[str, Any] | None:
        if self.fail_reads:
            raise LedgerUnavailable("ledger read failed")
        return None if self.payload is None else json.loads(json.dumps(self.payload))


class FileStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def save(self, payload: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    def load(self) -> dict[str, Any] | None:
        if not self.path.exists():
            return None
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise LedgerUnavailable("ledger read failed") from exc
