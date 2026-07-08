from corridor_intel.ingest import customs, prices


def test_upsert_and_query(store, fixtures):
    flows = customs.load_flows(fixtures / "customs_flows.csv")
    assert store.upsert(flows) == 16
    rows = store.rows("border_flows", "2026-06-16", "2026-06-30")
    assert len(rows) == 8  # 5 coal + 3 copper observations in the second half


def test_upsert_is_idempotent(store, fixtures):
    flows = customs.load_flows(fixtures / "customs_flows.csv")
    store.upsert(flows)
    store.upsert(flows)  # same natural keys — replaces, doesn't duplicate
    rows = store.rows("border_flows", "2026-06-01", "2026-06-30")
    assert len(rows) == 16


def test_flow_totals(store, fixtures):
    store.upsert(customs.load_flows(fixtures / "customs_flows.csv"))
    totals = store.flow_totals("2026-06-16", "2026-06-30")
    by_commodity = {t["commodity"]: t for t in totals}
    coal = by_commodity["coking_coal"]
    assert coal["volume_tonnes"] == 158900 + 149600 + 144200 + 151300 + 155800
    assert coal["observations"] == 5
    assert by_commodity["copper_concentrate"]["truck_count"] == 180 + 185 + 178


def test_latest_prices(store, fixtures):
    store.upsert(prices.load_prices(fixtures / "prices.csv"))
    latest = store.latest_prices("2026-06-16", "2026-06-30")
    by_commodity = {p["commodity"]: p for p in latest}
    assert float(by_commodity["coking_coal"]["price"]) == 1105  # 06-26 quote wins over 06-19
    assert by_commodity["coking_coal"]["date"] == "2026-06-26"
