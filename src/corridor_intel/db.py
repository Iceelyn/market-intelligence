"""SQLite time-series store.

SQLite is deliberate for v0 — one analyst, one file, zero ops. The schema is
plain enough to lift into Postgres when a second concurrent user shows up.
"""

from __future__ import annotations

import sqlite3
from dataclasses import asdict
from pathlib import Path

from .models import (
    BorderFlow,
    LicenseEvent,
    PolicySignal,
    PriceObservation,
    SatelliteObservation,
    StringerReport,
    columns,
)

DEFAULT_DB_PATH = Path("data/corridor.db")

# table name -> (record class, natural key for idempotent upserts)
TABLES: dict[str, tuple[type, tuple[str, ...]]] = {
    "border_flows": (BorderFlow, ("date", "crossing", "commodity", "direction", "source_id")),
    "prices": (PriceObservation, ("date", "commodity", "location", "basis", "source_id")),
    "satellite_observations": (SatelliteObservation, ("date", "site", "metric", "scene_id")),
    "license_events": (LicenseEvent, ("date", "registry_id", "event_type")),
    "policy_signals": (PolicySignal, ("date", "jurisdiction", "title_original")),
    "stringer_reports": (StringerReport, ("date", "reporter_id", "topic")),
}

_CLASS_TO_TABLE = {cls: name for name, (cls, _) in TABLES.items()}


class Store:
    def __init__(self, path: str | Path = DEFAULT_DB_PATH):
        self.path = Path(path)
        if self.path.parent and str(self.path) != ":memory:":
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.path))
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "Store":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def _init_schema(self) -> None:
        for table, (cls, key) in TABLES.items():
            cols = ", ".join(f"{c} TEXT" for c in columns(cls))
            self.conn.execute(
                f"CREATE TABLE IF NOT EXISTS {table} ({cols}, UNIQUE({', '.join(key)}))"
            )
        self.conn.commit()

    def upsert(self, records) -> int:
        """Insert records, replacing rows that share the table's natural key."""
        count = 0
        for record in records:
            table = _CLASS_TO_TABLE[type(record)]
            data = asdict(record)
            cols = ", ".join(data)
            placeholders = ", ".join("?" for _ in data)
            self.conn.execute(
                f"INSERT OR REPLACE INTO {table} ({cols}) VALUES ({placeholders})",
                list(data.values()),
            )
            count += 1
        self.conn.commit()
        return count

    def rows(self, table: str, start: str, end: str, order_by: str = "date") -> list[dict]:
        """All rows in a table with start <= date <= end (ISO dates sort lexically)."""
        cur = self.conn.execute(
            f"SELECT * FROM {table} WHERE date >= ? AND date <= ? ORDER BY {order_by}",
            (start, end),
        )
        return [dict(r) for r in cur.fetchall()]

    def flow_totals(self, start: str, end: str) -> list[dict]:
        """Volume and truck totals per crossing/commodity/direction for a period."""
        cur = self.conn.execute(
            """
            SELECT crossing, commodity, direction,
                   SUM(CAST(volume_tonnes AS REAL)) AS volume_tonnes,
                   SUM(CAST(truck_count AS INTEGER)) AS truck_count,
                   COUNT(*) AS observations,
                   MIN(confidence) AS best_confidence
            FROM border_flows
            WHERE date >= ? AND date <= ?
            GROUP BY crossing, commodity, direction
            ORDER BY crossing, commodity
            """,
            (start, end),
        )
        return [dict(r) for r in cur.fetchall()]

    def latest_prices(self, start: str, end: str) -> list[dict]:
        """Most recent price in the period per (commodity, location, basis)."""
        cur = self.conn.execute(
            """
            SELECT p.* FROM prices p
            JOIN (
                SELECT commodity, location, basis, MAX(date) AS date
                FROM prices WHERE date >= ? AND date <= ?
                GROUP BY commodity, location, basis
            ) latest USING (commodity, location, basis, date)
            ORDER BY p.commodity, p.location
            """,
            (start, end),
        )
        return [dict(r) for r in cur.fetchall()]
