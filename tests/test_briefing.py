from corridor_intel.briefing import build_briefing, prior_period
from corridor_intel.ingest import customs, licenses, news, prices, satellite, stringer


def test_prior_period():
    assert prior_period("2026-06-16", "2026-06-30") == ("2026-06-01", "2026-06-15")


def _load_all(store, fixtures, stringer_inbox):
    store.upsert(customs.load_flows(fixtures / "customs_flows.csv"))
    store.upsert(prices.load_prices(fixtures / "prices.csv"))
    store.upsert(satellite.load_observations(fixtures / "satellite_observations.json"))
    store.upsert(licenses.load_events(fixtures / "license_events.csv"))
    store.upsert(news.load_policy_signals(fixtures / "policy_signals.json"))
    store.upsert(stringer.load_inbox(stringer_inbox))


def test_briefing_end_to_end(store, fixtures, stringer_inbox):
    _load_all(store, fixtures, stringer_inbox)
    text = build_briefing(store, "2026-06-16", "2026-06-30")

    # All template sections present
    for heading in (
        "## Executive summary",
        "## Border flows",
        "## Prices",
        "## Logistics indicators",
        "## Licenses & policy",
        "## Field notes",
        "## Methodology & sourcing",
    ):
        assert heading in text

    # Period totals and the change vs the prior fortnight
    assert "759,800" in text  # coking coal H2 June total
    assert "-12.1%" in text  # vs 863,900 t in H1 June
    assert "1,105 CNY/t" in text
    assert "MV-009812" in text and "suspended" in text
    assert "Ganqimaodu freight lanes" in text
    assert "UNCORROBORATED" in text  # C-grade stringer note is flagged
    assert "corroborated by sat-s2" in text


def test_briefing_handles_empty_period(store):
    text = build_briefing(store, "2025-01-01", "2025-01-15")
    assert "_No flow observations in this period._" in text
    assert "_No field reports this period._" in text
