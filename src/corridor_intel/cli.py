"""Command-line interface.

    python -m corridor_intel ingest --all
    python -m corridor_intel ingest --flows data/fixtures/customs_flows.csv
    python -m corridor_intel report --start 2026-06-16 --end 2026-06-30 [-o out.md]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import briefing
from .db import DEFAULT_DB_PATH, Store
from .ingest import customs, licenses, news, prices, satellite, stringer

FIXTURES = Path("data/fixtures")
STRINGER_INBOX = Path("data/stringer_inbox")


def _ingest(args: argparse.Namespace) -> int:
    with Store(args.db) as store:
        total = 0
        jobs = []
        if args.all or args.flows:
            jobs.append(("border flows", customs.load_flows(args.flows or FIXTURES / "customs_flows.csv")))
        if args.all or args.prices:
            jobs.append(("prices", prices.load_prices(args.prices or FIXTURES / "prices.csv")))
        if args.all or args.satellite:
            jobs.append(
                ("satellite", satellite.load_observations(args.satellite or FIXTURES / "satellite_observations.json"))
            )
        if args.all or args.licenses:
            jobs.append(("license events", licenses.load_events(args.licenses or FIXTURES / "license_events.csv")))
        if args.all or args.policy:
            jobs.append(("policy signals", news.load_policy_signals(args.policy or FIXTURES / "policy_signals.json")))
        if args.all or args.stringer:
            jobs.append(("stringer reports", stringer.load_inbox(args.stringer or STRINGER_INBOX)))
        if not jobs:
            print("Nothing to ingest — pass --all or a specific source flag.", file=sys.stderr)
            return 2
        for label, records in jobs:
            n = store.upsert(records)
            total += n
            print(f"  {label}: {n} record(s)")
        print(f"Ingested {total} record(s) into {args.db}")
    return 0


def _report(args: argparse.Namespace) -> int:
    with Store(args.db) as store:
        text = briefing.build_briefing(store, args.start, args.end)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"Briefing written to {args.output}")
    else:
        print(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="corridor_intel", description=__doc__)
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="path to the SQLite store")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ingest = sub.add_parser("ingest", help="load source files into the store")
    p_ingest.add_argument("--all", action="store_true", help="ingest all default fixture paths")
    p_ingest.add_argument("--flows", help="border flows CSV")
    p_ingest.add_argument("--prices", help="prices CSV")
    p_ingest.add_argument("--satellite", help="satellite observations JSON")
    p_ingest.add_argument("--licenses", help="license events CSV")
    p_ingest.add_argument("--policy", help="policy signals JSON")
    p_ingest.add_argument("--stringer", help="stringer inbox directory")
    p_ingest.set_defaults(func=_ingest)

    p_report = sub.add_parser("report", help="render the biweekly briefing")
    p_report.add_argument("--start", required=True, help="period start, YYYY-MM-DD")
    p_report.add_argument("--end", required=True, help="period end, YYYY-MM-DD")
    p_report.add_argument("-o", "--output", help="write Markdown here instead of stdout")
    p_report.set_defaults(func=_report)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
