from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from qs_v2.clock import iso


SCHEMA = """
CREATE TABLE IF NOT EXISTS workspaces (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  created_at TEXT NOT NULL,
  disclosure_accepted INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS members (
  workspace_id TEXT NOT NULL,
  actor_id TEXT NOT NULL,
  role TEXT NOT NULL,
  revoked INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (workspace_id, actor_id)
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  workspace_id TEXT NOT NULL,
  sequence INTEGER NOT NULL,
  kind TEXT NOT NULL,
  actor_id TEXT,
  event_time TEXT NOT NULL,
  receipt_time TEXT NOT NULL,
  processing_time TEXT NOT NULL,
  payload TEXT NOT NULL,
  UNIQUE (workspace_id, sequence)
);
CREATE TABLE IF NOT EXISTS records (
  workspace_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  record_id TEXT NOT NULL,
  body TEXT NOT NULL,
  PRIMARY KEY (workspace_id, kind, record_id)
);
CREATE TABLE IF NOT EXISTS leases (
  account_id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL,
  owner TEXT NOT NULL,
  fence INTEGER NOT NULL,
  heartbeat_at TEXT NOT NULL,
  color TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS paper_views (
  workspace_id TEXT NOT NULL,
  provider TEXT NOT NULL,
  account_id TEXT NOT NULL,
  payload TEXT NOT NULL,
  PRIMARY KEY (workspace_id, provider, account_id)
);
CREATE TABLE IF NOT EXISTS meta (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
"""


def default_db_path() -> Path:
    return Path(__file__).resolve().parents[3] / "data" / "operating" / "quantshift.sqlite"


class TenantStore:
    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path else default_db_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def now(self) -> str:
        return iso(datetime.now(timezone.utc))

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Cursor:
        cur = self._conn.execute(sql, params)
        self._conn.commit()
        return cur

    def query(self, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        return [dict(row) for row in self._conn.execute(sql, params).fetchall()]

    def one(self, sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
        row = self._conn.execute(sql, params).fetchone()
        return None if row is None else dict(row)

    def put_record(self, workspace_id: str, kind: str, record_id: str, body: dict[str, Any]) -> None:
        self.execute(
            "INSERT INTO records(workspace_id, kind, record_id, body) VALUES(?,?,?,?) "
            "ON CONFLICT(workspace_id, kind, record_id) DO UPDATE SET body=excluded.body",
            (workspace_id, kind, record_id, json.dumps(body, default=str)),
        )

    def get_record(self, workspace_id: str, kind: str, record_id: str) -> dict[str, Any] | None:
        row = self.one(
            "SELECT body FROM records WHERE workspace_id=? AND kind=? AND record_id=?",
            (workspace_id, kind, record_id),
        )
        return None if row is None else json.loads(row["body"])

    def list_records(self, workspace_id: str, kind: str) -> list[dict[str, Any]]:
        rows = self.query(
            "SELECT body FROM records WHERE workspace_id=? AND kind=? ORDER BY record_id",
            (workspace_id, kind),
        )
        return [json.loads(row["body"]) for row in rows]

    def next_sequence(self, workspace_id: str) -> int:
        row = self.one("SELECT MAX(sequence) AS seq FROM events WHERE workspace_id=?", (workspace_id,))
        return int(row["seq"] or 0) + 1

    def append_event(
        self,
        workspace_id: str,
        kind: str,
        payload: dict[str, Any],
        *,
        actor_id: str | None = None,
        event_time: str | None = None,
        receipt_time: str | None = None,
    ) -> dict[str, Any]:
        processing = self.now()
        event = {
            "workspace_id": workspace_id,
            "sequence": self.next_sequence(workspace_id),
            "kind": kind,
            "actor_id": actor_id,
            "event_time": event_time or processing,
            "receipt_time": receipt_time or processing,
            "processing_time": processing,
            "payload": payload,
        }
        self.execute(
            "INSERT INTO events(workspace_id, sequence, kind, actor_id, event_time, receipt_time, processing_time, payload) "
            "VALUES(?,?,?,?,?,?,?,?)",
            (
                workspace_id,
                event["sequence"],
                kind,
                actor_id,
                event["event_time"],
                event["receipt_time"],
                event["processing_time"],
                json.dumps(payload, default=str),
            ),
        )
        return event

    def list_events(self, workspace_id: str) -> list[dict[str, Any]]:
        rows = self.query(
            "SELECT sequence, kind, actor_id, event_time, receipt_time, processing_time, payload "
            "FROM events WHERE workspace_id=? ORDER BY sequence",
            (workspace_id,),
        )
        events = []
        for row in rows:
            item = dict(row)
            item["payload"] = json.loads(item["payload"])
            events.append(item)
        return events

    def backup(self, target: str | Path) -> Path:
        dest = Path(target)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(dest) as copy:
            self._conn.backup(copy)
        return dest
