# Corridor Intel — frontier & China-adjacent minerals intelligence

Subscription intelligence on the mineral supply that S&P Global, Benchmark, and
Fastmarkets cover poorly: frontier and China-adjacent supply across Mongolia,
Central Asia, and the overland China corridor. Production, border and logistics
flows, license changes, and policy signals — read from Mongolian- and
Chinese-language sources and verified on the ground.

**v0 product:** a paid, biweekly intelligence briefing on one corridor and two
commodities — Mongolian coking coal and copper-concentrate border flows through
Gashuunsukhait–Ganqimaodu (GS–GM). Sold per-seat to trading desks, miners
scouting the region, DFIs, and policy buyers. Software stays lightweight until
the briefing has paying subscribers.

## What's in this repo

| Path | What it is |
|---|---|
| `docs/product-plan.md` | The wedge, milestone sequence, business model, risks |
| `docs/data-sources.md` | Source registry with provenance and confidence rules |
| `docs/briefing-template.md` | Structure of the biweekly note |
| `src/corridor_intel/` | Python pipeline: ingest → SQLite time-series store → briefing markdown |
| `data/fixtures/` | **Illustrative sample data only** — realistic in shape, invented in value |
| `data/stringer_inbox/` | Drop-off directory for structured field reports (YAML) |
| `tests/` | Pytest suite covering ingest, storage, and briefing generation |

## Quick start

Requires Python 3.11+ and PyYAML (stdlib otherwise — no heavy infrastructure).

```bash
pip install -e ".[dev]"

# Load the sample fixtures into a local SQLite store
python -m corridor_intel ingest --all

# Render the biweekly briefing for the second half of June 2026
python -m corridor_intel report --start 2026-06-16 --end 2026-06-30

# Run the tests
pytest
```

`ingest` is idempotent — re-running it updates rather than duplicates rows.
The briefing renders as Markdown to stdout or to a file with `-o`.

## Pipeline design

```
official registries ─┐
customs / border data ─┤
satellite (Sentinel-2) ─┼─► ingest/ ─► SQLite time-series store ─► briefing.py ─► biweekly note
stringer field reports ─┤                                        └► (later) dashboards / API
local-language news ────┘        └ optional LLM layer (llm.py) structures
                                   Mongolian/Chinese news into records
```

Every record carries provenance: `source_id`, source type (official /
satellite / stringer / media), confidence grade, and retrieval timestamp.
Cross-source corroboration is the product's core discipline — see
`docs/data-sources.md`.

The LLM layer (`corridor_intel.llm`) is optional: it uses the Anthropic API to
structure local-language news into `PolicySignal` records. It activates only
when the `anthropic` package is installed and credentials are configured;
everything else runs without it.

## Roadmap

1. **Research briefing** (this repo's v0) — revenue and credibility first.
2. **Structured dataset subscription** — the same store, delivered as data.
3. **API / dashboard product** — Metabase/Retool first, custom later.
4. **Expand corridors, then commodities** — Central Asia next, then Africa.

See `docs/product-plan.md` for the full plan and risk register.
