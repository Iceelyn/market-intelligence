"""Policy signals from Mongolian- and Chinese-language sources.

v0 reads analyst-structured JSON. `corridor_intel.llm.structure_policy_item`
can draft the structured record from raw local-language text; a human reviews
before it enters the store — the LLM drafts, it does not publish.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..models import PolicySignal


def load_policy_signals(path: str | Path) -> list[PolicySignal]:
    items = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        PolicySignal(
            source_id=item["source_id"],
            source_type=item.get("source_type", "media"),
            confidence=item["confidence"],
            date=item["date"],
            jurisdiction=item["jurisdiction"],
            title_original=item["title_original"],
            language=item["language"],
            summary_en=item["summary_en"],
            expected_impact=item["expected_impact"],
            source_url=item["source_url"],
        )
        for item in items
    ]
