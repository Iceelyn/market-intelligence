# Data source registry

Every record in the store carries four provenance fields:

| Field | Meaning |
|---|---|
| `source_id` | Stable identifier for the feed or reporter (see registry below) |
| `source_type` | `official` \| `satellite` \| `stringer` \| `media` |
| `confidence` | `A` corroborated by ≥2 independent source types · `B` single reliable source · `C` single uncorroborated source · `D` rumor/unverified |
| `retrieved_at` | UTC timestamp the record entered the pipeline |

Publishing rule: nothing below confidence `B` appears in a briefing as fact.
`C`/`D` material may appear only in "field notes", clearly flagged as
unverified. Upgrades to `A` require corroboration across *source types*
(e.g. stringer + satellite), not two outlets repeating one another.

## Registry

| source_id | Type | What it is | Cadence | Legal basis / access notes |
|---|---|---|---|---|
| `mn-customs` | official | Mongolian Customs (ГЕГ) trade statistics — export volumes/values by commodity and crossing | monthly, ~3wk lag | Publicly published statistics |
| `mn-mrpam` | official | MRPAM (АМГТГ) mineral license registry — grants, transfers, revocations, suspensions | weekly scrape | Public registry |
| `mn-nso` | official | National Statistics Office — production and freight series | monthly | Public |
| `cn-customs` | official | China GACC import statistics, Inner Mongolia crossings | monthly | Public |
| `sat-s2` | satellite | Sentinel-2 L2A scenes over Gashuunsukhait/Ganqimaodu — truck queue length, stockpile footprint | ~5-day revisit, cloud-dependent | Copernicus open license |
| `sat-planet` | satellite | Planet daily imagery (planned, post-revenue) | daily | Commercial license |
| `str-*` | stringer | Pseudonymous field reporters at mines, transport companies, border agents | event-driven | Consent-based; identities held offline, never in the store |
| `med-mn-*` | media | Mongolian-language business/policy press | daily | Public reporting |
| `med-cn-*` | media | Chinese-language trade press and provincial announcements | daily | Public reporting |

## Handling rules

- **Official data** is treated as ground truth for *totals* but arrives with a
  lag; satellite and stringer data lead it by weeks and are reconciled when
  the official series lands.
- **Satellite metrics** are derived indicators, not measurements: report the
  metric (queue length, stockpile area) with scene ID and date, never invent
  tonnage from pixels without a calibrated model.
- **Stringer reports** enter through `data/stringer_inbox/` as structured
  YAML, are validated on ingest, and start at confidence `C` until
  corroborated.
- **Local-language media** is summarized and structured (optionally with the
  LLM layer in `corridor_intel.llm`); the original-language title and URL are
  always preserved so any claim can be traced to source.
- **No scraped personal data, no paid leaks, no non-public government data.**
  The moat is reading what's public in languages competitors don't read, and
  seeing what's physically observable — not acquiring data illegally.
