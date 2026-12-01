"""Alias-table coverage report.

For each metric and company, how many of the last fiscal years resolve cleanly,
and why the others don't. Used to improve the alias table.

Guard (decision 0002): by default only DEV and CALIBRATION companies are shown, so
the alias table is not shaped by test companies. Asking for test companies needs an
explicit flag, and that choice should be logged as a deviation.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from assay.bench.factbook import Status, coverage, resolve_metric
from assay.bench.metrics import ALIAS_TABLE_VERSION, METRICS
from assay.evidence.xbrl import FactStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Alias-table coverage report")
    parser.add_argument("--splits-file", type=Path, default=Path("bench/splits.json"))
    parser.add_argument("--companies", type=Path, default=Path("bench/companies.json"))
    parser.add_argument("--db", type=Path, default=Path("data/facts.sqlite"))
    parser.add_argument("--splits", nargs="+", default=["dev", "calibration"])
    parser.add_argument("--years", type=int, default=6)
    parser.add_argument(
        "--allow-test",
        action="store_true",
        help="DEVIATION from decision 0002: look at test companies. Log it if you use this.",
    )
    args = parser.parse_args(argv)

    if "test" in args.splits and not args.allow_test:
        parser.error("test companies are off limits while building the alias table (0002)")

    splits = json.loads(args.splits_file.read_text(encoding="utf-8"))
    companies = {c["ticker"]: c for c in json.loads(args.companies.read_text(encoding="utf-8"))}
    tickers = [t for s in args.splits for t in splits[s]]
    store = FactStore(args.db)

    print(f"alias table {ALIAS_TABLE_VERSION}; last {args.years} fiscal years; {tickers}\n")
    totals = {s: 0 for s in Status}
    for metric_name in METRICS:
        print(metric_name)
        for ticker in tickers:
            rows = resolve_metric(store, companies[ticker]["cik"], metric_name, args.years)
            counts = coverage(rows)
            for status, n in counts.items():
                totals[status] += n
            bad = ", ".join(f"{s.value}={n}" for s, n in counts.items() if n and s is not Status.OK)
            concepts = sorted({r.concept for r in rows if r.status is Status.OK and r.concept})
            short = ",".join(c[:28] for c in concepts)
            print(f"  {ticker:5s} ok {counts[Status.OK]}/{len(rows)}  {bad:28s} {short}")
    grand = sum(totals.values())
    print(
        "\ntotal: "
        + ", ".join(f"{s.value}={n}" for s, n in totals.items())
        + f"  ({totals[Status.OK] / grand:.0%} usable of {grand})"
    )
    store.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
