"""Border price observations, assessed from trade press and stringer checks."""

from __future__ import annotations

from pathlib import Path

from ..models import PriceObservation
from ._common import read_csv


def load_prices(path: str | Path) -> list[PriceObservation]:
    return [
        PriceObservation(
            source_id=row["source_id"],
            source_type=row["source_type"],
            confidence=row["confidence"],
            date=row["date"],
            commodity=row["commodity"],
            location=row["location"],
            basis=row["basis"],
            price=float(row["price"]),
            currency=row["currency"],
            unit=row["unit"],
        )
        for row in read_csv(path)
    ]
