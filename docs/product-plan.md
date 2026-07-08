# Product plan

## The wedge

Don't build a generic commodity terminal against S&P Global and Benchmark
Mineral Intelligence. Build the frontier- and China-adjacent supply layer they
are weakest on — real production, logistics, and policy signal from Mongolia,
Central Asia, and the overland China corridor — and sell it as the piece the
incumbents can't see.

## Why now

- Copper faces a potential ~30% supply shortfall by 2035.
- Over 60% of critical-mineral demand moves through international trade.
- Governments are stockpiling and taking equity stakes in miners (MP
  Materials, Lithium Americas); the EU has fast-tracked 47 strategic projects.
- Automakers, utilities, and defense primes are being forced by governments to
  de-risk supply. They will pay for visibility into supply they can't
  otherwise get — and the Mongolia–China corridor is a genuine blind spot for
  Western analysts.

## v0: the research briefing (weeks, not months)

Sell a research briefing before building software. A paid, biweekly
intelligence note on **one corridor + two commodities**: Mongolian coking coal
and copper-concentrate border flows through Gashuunsukhait–Ganqimaodu.

Contents per issue (see `briefing-template.md`):

- Border volumes and truck/rail throughput, with period-over-period change
- Border prices and differentials
- Satellite-derived logistics indicators (truck queues, stockpiles)
- License registry changes and policy signals, translated and interpreted
- Verified field notes from the stringer network

Sold per-seat to trading desks and DFIs. This validates willingness-to-pay
and builds credibility before a line of product code beyond this repo.

## The moat: data sources

1. **Mongolian government license registries + customs/border data** —
   official, but published in Mongolian and rarely read by Western firms.
2. **Satellite** — truck queues and stockpiles at Gashuunsukhait/Ganqimaodu.
   Free Sentinel-2 to start; paid Planet for daily cadence once revenue
   supports it.
3. **A human stringer network** — contacts at mines, transporters, and border
   agents. Structured intake (see `data/stringer_inbox/`), pseudonymous
   reporter IDs, corroboration tracking.
4. **Mongolian- and Chinese-language sources** Western firms don't read.
   This is the real, durable edge.

## Tech posture

Lightweight at first: Python pipelines → a clean time-series database
(SQLite now, Postgres when a second user needs concurrent access) →
dashboards (Metabase/Retool). An LLM layer summarizes and structures
local-language news and policy. Later: an API and a proper dashboard product.
**No heavy infrastructure until the briefing has paying subscribers.**

## First design partners (3–5 paying)

- A commodity trading desk
- A Western miner scouting the region
- A DFI doing due diligence
- A government/policy buyer

## Milestone sequence

1. Research briefing → revenue + credibility
2. Structured dataset subscription
3. API / dashboard
4. Expand corridors (Central Asia), then commodities, then Africa

## Business model

Data/SaaS subscription. High willingness-to-pay per seat because a single
sourcing decision moves millions. Land with the briefing, expand into data
and API.

## Team

The two founders are the domain and the network — corridor position,
local-language reach, and policy fluency that sells to DFI and government
buyers. First hire: one data/geospatial engineer.

## Risk register

| Risk | Mitigation |
|---|---|
| Incumbents extend into the niche | Stay deep and proprietary: human network + satellite + local-language, combined. Any one leg is copyable; the corroborated stack is not. |
| Narrow early market | Price high to a few buyers; widen corridors before broadening commodities. |
| Legal access to customs/border data | Use only lawfully published or independently observable data. Corroborate across human + satellite sources; verify and record provenance of every feed (see `data-sources.md`). |
| Stringer safety and source protection | Pseudonymous reporter IDs, no raw identities in the database, aggregate before publishing. |
