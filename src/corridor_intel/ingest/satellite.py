"""Satellite-derived logistics indicators.

v0 reads pre-computed metrics (truck queue length, stockpile footprint) from
JSON produced by an analyst working over Sentinel-2 scenes. The metric
extraction itself moves in-repo once the geospatial hire lands.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..models import SatelliteObservation

METRICS = {"truck_queue_km", "stockpile_area_m2", "railcar_count"}


def load_observations(path: str | Path) -> list[SatelliteObservation]:
    items = json.loads(Path(path).read_text(encoding="utf-8"))
    observations = []
    for item in items:
        if item["metric"] not in METRICS:
            raise ValueError(f"unknown satellite metric: {item['metric']!r}")
        observations.append(
            SatelliteObservation(
                source_id=item["source_id"],
                source_type="satellite",
                confidence=item["confidence"],
                date=item["date"],
                site=item["site"],
                metric=item["metric"],
                value=float(item["value"]),
                unit=item["unit"],
                scene_id=item["scene_id"],
            )
        )
    return observations
