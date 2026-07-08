"""MRPAM mineral license registry events."""

from __future__ import annotations

from pathlib import Path

from ..models import LicenseEvent
from ._common import read_csv

EVENT_TYPES = {"granted", "transferred", "revoked", "suspended", "extended"}


def load_events(path: str | Path) -> list[LicenseEvent]:
    events = []
    for row in read_csv(path):
        if row["event_type"] not in EVENT_TYPES:
            raise ValueError(f"unknown license event_type: {row['event_type']!r}")
        events.append(
            LicenseEvent(
                source_id=row["source_id"],
                source_type="official",
                confidence=row["confidence"],
                date=row["date"],
                registry_id=row["registry_id"],
                holder=row["holder"],
                commodity=row["commodity"],
                event_type=row["event_type"],
                area_name=row["area_name"],
                aimag=row["aimag"],
            )
        )
    return events
