"""Render the biweekly briefing (Markdown) from the store.

Structure follows docs/briefing-template.md. Every figure comes from a stored
record with provenance; the change columns compare against the equal-length
period immediately before the requested one.
"""

from __future__ import annotations

from datetime import date, timedelta

from .db import Store

CONFIDENCE_LEGEND = (
    "Confidence grades: **A** corroborated by ≥2 independent source types · "
    "**B** single reliable source · **C** single uncorroborated source · "
    "**D** rumor/unverified. Grades C/D appear only in Field notes."
)


def prior_period(start: str, end: str) -> tuple[str, str]:
    s, e = date.fromisoformat(start), date.fromisoformat(end)
    length = (e - s).days
    prior_end = s - timedelta(days=1)
    prior_start = prior_end - timedelta(days=length)
    return prior_start.isoformat(), prior_end.isoformat()


def _pct_change(current: float, previous: float) -> str:
    if not previous:
        return "n/a"
    change = (current - previous) / previous * 100
    return f"{change:+.1f}%"


def build_briefing(store: Store, start: str, end: str) -> str:
    p_start, p_end = prior_period(start, end)
    flows = store.flow_totals(start, end)
    prior_flows = {
        (f["crossing"], f["commodity"], f["direction"]): f
        for f in store.flow_totals(p_start, p_end)
    }
    prices = store.latest_prices(start, end)
    prior_prices = {
        (p["commodity"], p["location"], p["basis"]): p
        for p in store.latest_prices(p_start, p_end)
    }
    satellite = store.rows("satellite_observations", start, end)
    licenses = store.rows("license_events", start, end)
    policy = store.rows("policy_signals", start, end)
    field_notes = store.rows("stringer_reports", start, end)

    out: list[str] = []
    add = out.append

    add("# Corridor Intel — Mongolia → China overland corridor")
    add("")
    add(f"**Coverage:** Gashuunsukhait–Ganqimaodu · coking coal, copper concentrate")
    add(f"**Period:** {start} to {end} (compared with {p_start} to {p_end})")
    add("")

    # Executive summary — one bullet per flow line plus counts of other signals.
    add("## Executive summary")
    add("")
    for f in flows:
        key = (f["crossing"], f["commodity"], f["direction"])
        prev = prior_flows.get(key, {})
        change = _pct_change(f["volume_tonnes"], prev.get("volume_tonnes", 0))
        add(
            f"- {f['commodity'].replace('_', ' ').title()} {f['direction']}s via "
            f"{f['crossing']}: **{f['volume_tonnes']:,.0f} t** ({change} vs prior period)."
        )
    if licenses:
        add(f"- {len(licenses)} license registry event(s) this period — see Licenses & policy.")
    if policy:
        add(f"- {len(policy)} policy signal(s) tracked in local-language sources.")
    add("")

    add("## Border flows")
    add("")
    if flows:
        add("| Crossing | Commodity | Direction | Volume (t) | vs prior | Trucks | Confidence |")
        add("|---|---|---|---:|---:|---:|:--:|")
        for f in flows:
            key = (f["crossing"], f["commodity"], f["direction"])
            prev = prior_flows.get(key, {})
            change = _pct_change(f["volume_tonnes"], prev.get("volume_tonnes", 0))
            trucks = f"{f['truck_count']:,}" if f["truck_count"] else "—"
            add(
                f"| {f['crossing']} | {f['commodity'].replace('_', ' ')} | {f['direction']} "
                f"| {f['volume_tonnes']:,.0f} | {change} | {trucks} | {f['best_confidence']} |"
            )
    else:
        add("_No flow observations in this period._")
    add("")

    add("## Prices")
    add("")
    if prices:
        add("| Commodity | Basis | Price | vs prior | Date | Source | Confidence |")
        add("|---|---|---:|---:|---|---|:--:|")
        for p in prices:
            key = (p["commodity"], p["location"], p["basis"])
            prev = prior_prices.get(key, {})
            change = _pct_change(float(p["price"]), float(prev.get("price", 0) or 0))
            add(
                f"| {p['commodity'].replace('_', ' ')} | {p['basis']}, {p['location']} "
                f"| {float(p['price']):,.0f} {p['currency']}/{p['unit']} | {change} "
                f"| {p['date']} | {p['source_id']} | {p['confidence']} |"
            )
    else:
        add("_No price observations in this period._")
    add("")

    add("## Logistics indicators (satellite)")
    add("")
    if satellite:
        add("| Date | Site | Metric | Value | Scene | Confidence |")
        add("|---|---|---|---:|---|:--:|")
        for s in satellite:
            add(
                f"| {s['date']} | {s['site']} | {s['metric']} "
                f"| {float(s['value']):,.1f} {s['unit']} | {s['scene_id']} | {s['confidence']} |"
            )
    else:
        add("_No usable scenes this period (cloud cover or revisit gap)._")
    add("")

    add("## Licenses & policy")
    add("")
    for ev in licenses:
        add(
            f"- **{ev['date']}** · License {ev['registry_id']} ({ev['area_name']}, {ev['aimag']}) "
            f"**{ev['event_type']}** — holder {ev['holder']}, {ev['commodity'].replace('_', ' ')}. "
            f"[{ev['source_id']}, {ev['confidence']}]"
        )
    for sig in policy:
        add(
            f"- **{sig['date']}** · {sig['jurisdiction']}: {sig['summary_en']} "
            f"_Expected impact: {sig['expected_impact']}_ "
            f"(orig. {sig['language']}: “{sig['title_original']}”, {sig['source_url']}) "
            f"[{sig['source_id']}, {sig['confidence']}]"
        )
    if not licenses and not policy:
        add("_No registry events or policy signals this period._")
    add("")

    add("## Field notes")
    add("")
    for note in field_notes:
        flag = (
            f"corroborated by {note['corroborated_by']}"
            if note["corroborated_by"]
            else "UNCORROBORATED"
        )
        add(
            f"- **{note['date']}** · {note['location']} ({note['reporter_id']}, "
            f"{note['confidence']}, {flag}): {note['text']}"
        )
    if not field_notes:
        add("_No field reports this period._")
    add("")

    add("## Methodology & sourcing")
    add("")
    add(
        "Figures combine official Mongolian customs/registry data, satellite-derived "
        "indicators over the border crossings, structured field reports from a "
        "pseudonymous stringer network, and Mongolian- and Chinese-language press. "
        "Official series lag ~3 weeks; satellite and field data lead them and are "
        "reconciled when official figures land."
    )
    add("")
    add(CONFIDENCE_LEGEND)
    add("")

    return "\n".join(out)
