"""Structured field reports from the stringer network.

Reports arrive as YAML files in an inbox directory (one file per report).
Reporter identities never enter the store — only pseudonymous IDs. Reports
start at confidence C until corroborated by another source type.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from ..models import StringerReport

REQUIRED_FIELDS = {"date", "reporter_id", "location", "topic", "text"}


def load_report(path: str | Path) -> StringerReport:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    missing = REQUIRED_FIELDS - set(data)
    if missing:
        raise ValueError(f"{path}: missing fields {sorted(missing)}")
    return StringerReport(
        source_id=data["reporter_id"],
        source_type="stringer",
        confidence=data.get("confidence", "C"),
        date=str(data["date"]),
        reporter_id=data["reporter_id"],
        location=data["location"],
        topic=data["topic"],
        text=data["text"].strip(),
        corroborated_by=data.get("corroborated_by", ""),
    )


def load_inbox(directory: str | Path) -> list[StringerReport]:
    paths = sorted(Path(directory).glob("*.yaml")) + sorted(Path(directory).glob("*.yml"))
    return [load_report(p) for p in paths]
