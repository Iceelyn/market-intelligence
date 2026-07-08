"""Record types for the corridor time-series store.

Every record carries provenance (source_id, source_type, confidence,
retrieved_at) — see docs/data-sources.md for the grading rules.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from datetime import datetime, timezone

SOURCE_TYPES = ("official", "satellite", "stringer", "media")
CONFIDENCE_GRADES = ("A", "B", "C", "D")


def _utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Provenance:
    source_id: str
    source_type: str
    confidence: str
    retrieved_at: str = field(default_factory=_utcnow)

    def __post_init__(self) -> None:
        if self.source_type not in SOURCE_TYPES:
            raise ValueError(f"unknown source_type: {self.source_type!r}")
        if self.confidence not in CONFIDENCE_GRADES:
            raise ValueError(f"unknown confidence grade: {self.confidence!r}")


@dataclass
class BorderFlow(Provenance):
    """Daily commodity flow through a border crossing."""

    date: str = ""
    crossing: str = ""
    commodity: str = ""
    direction: str = "export"  # from Mongolia's perspective
    volume_tonnes: float = 0.0
    truck_count: int | None = None


@dataclass
class PriceObservation(Provenance):
    """A price quote or assessment at a specific basis."""

    date: str = ""
    commodity: str = ""
    location: str = ""
    basis: str = ""  # e.g. "DAP Ganqimaodu"
    price: float = 0.0
    currency: str = "CNY"
    unit: str = "t"


@dataclass
class SatelliteObservation(Provenance):
    """A derived indicator from a satellite scene — a metric, not a measurement."""

    date: str = ""
    site: str = ""
    metric: str = ""  # e.g. "truck_queue_km", "stockpile_area_m2"
    value: float = 0.0
    unit: str = ""
    scene_id: str = ""


@dataclass
class LicenseEvent(Provenance):
    """A change in the MRPAM mineral license registry."""

    date: str = ""
    registry_id: str = ""
    holder: str = ""
    commodity: str = ""
    event_type: str = ""  # granted | transferred | revoked | suspended | extended
    area_name: str = ""
    aimag: str = ""


@dataclass
class PolicySignal(Provenance):
    """A policy or regulatory development, traced to its original-language source."""

    date: str = ""
    jurisdiction: str = ""
    title_original: str = ""
    language: str = ""
    summary_en: str = ""
    expected_impact: str = ""
    source_url: str = ""


@dataclass
class StringerReport(Provenance):
    """A structured field report from a pseudonymous reporter."""

    date: str = ""
    reporter_id: str = ""  # pseudonymous, e.g. "str-gs-01"; identities never enter the store
    location: str = ""
    topic: str = ""
    text: str = ""
    corroborated_by: str = ""  # comma-separated source_ids, empty if uncorroborated


def columns(record_cls: type) -> list[str]:
    """Column names for a record class, in declaration order."""
    return [f.name for f in fields(record_cls)]
