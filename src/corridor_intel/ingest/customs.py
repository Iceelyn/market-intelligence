"""Border flow data — Mongolian customs exports and border-post counts.

v0 reads a CSV exported from the published statistics; a scraper for the
customs portal replaces the manual export later.
"""

from __future__ import annotations

from pathlib import Path

from ..models import BorderFlow
from ._common import read_csv


def load_flows(path: str | Path) -> list[BorderFlow]:
    flows = []
    for row in read_csv(path):
        flows.append(
            BorderFlow(
                source_id=row["source_id"],
                source_type="official",
                confidence=row["confidence"],
                date=row["date"],
                crossing=row["crossing"],
                commodity=row["commodity"],
                direction=row.get("direction", "export"),
                volume_tonnes=float(row["volume_tonnes"]),
                truck_count=int(row["truck_count"]) if row.get("truck_count") else None,
            )
        )
    return flows
