import pytest

from corridor_intel.ingest import customs, licenses, news, prices, satellite, stringer


def test_load_flows(fixtures):
    flows = customs.load_flows(fixtures / "customs_flows.csv")
    assert len(flows) == 16
    coal = [f for f in flows if f.commodity == "coking_coal"]
    assert len(coal) == 10
    assert all(f.source_type == "official" for f in flows)
    assert all(f.volume_tonnes > 0 for f in flows)


def test_load_prices(fixtures):
    quotes = prices.load_prices(fixtures / "prices.csv")
    assert len(quotes) == 6
    assert {q.currency for q in quotes} == {"CNY", "USD"}


def test_load_satellite(fixtures):
    obs = satellite.load_observations(fixtures / "satellite_observations.json")
    assert len(obs) == 5
    assert all(o.scene_id.startswith("S2") for o in obs)


def test_load_satellite_rejects_unknown_metric(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(
        '[{"date": "2026-06-01", "site": "X", "metric": "vibes", "value": 1,'
        ' "unit": "u", "scene_id": "s", "source_id": "sat-s2", "confidence": "B"}]'
    )
    with pytest.raises(ValueError, match="unknown satellite metric"):
        satellite.load_observations(bad)


def test_load_license_events(fixtures):
    events = licenses.load_events(fixtures / "license_events.csv")
    assert len(events) == 3
    assert {e.event_type for e in events} == {"extended", "transferred", "suspended"}


def test_load_policy_signals(fixtures):
    signals = news.load_policy_signals(fixtures / "policy_signals.json")
    assert len(signals) == 2
    assert {s.language for s in signals} == {"mn", "zh"}
    assert all(s.title_original and s.source_url for s in signals)


def test_load_stringer_inbox(stringer_inbox):
    reports = stringer.load_inbox(stringer_inbox)
    assert len(reports) == 2
    corroborated = next(r for r in reports if r.reporter_id == "str-gs-01")
    assert corroborated.corroborated_by == "sat-s2"
    uncorroborated = next(r for r in reports if r.reporter_id == "str-ug-02")
    assert uncorroborated.confidence == "C"
    assert uncorroborated.corroborated_by == ""


def test_stringer_report_requires_fields(tmp_path):
    incomplete = tmp_path / "r.yaml"
    incomplete.write_text("date: 2026-06-01\nreporter_id: str-x\n")
    with pytest.raises(ValueError, match="missing fields"):
        stringer.load_report(incomplete)


def test_provenance_validation():
    from corridor_intel.models import BorderFlow

    with pytest.raises(ValueError, match="source_type"):
        BorderFlow(source_id="x", source_type="hearsay", confidence="B")
    with pytest.raises(ValueError, match="confidence"):
        BorderFlow(source_id="x", source_type="official", confidence="Z")
