"""Download recent 10-Ks for the benchmark companies and cut them into chunks.

python -m assay.corpus.build --splits dev calibration --filings 2
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from assay.bench.crosscheck import filing_document
from assay.bench.factbook import naming_offset
from assay.bench.periods import fiscal_year_label
from assay.corpus.filings import build_chunks, write_chunks
from assay.evidence.sec import SecClient
from assay.evidence.xbrl import FactStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the filing-text corpus")
    parser.add_argument("--splits", nargs="+", default=["dev", "calibration"])
    parser.add_argument("--filings", type=int, default=2, help="latest N 10-Ks per company")
    parser.add_argument("--out-dir", type=Path, default=Path("data/corpus"))
    parser.add_argument("--companies", type=Path, default=Path("bench/companies.json"))
    parser.add_argument("--splits-file", type=Path, default=Path("bench/splits.json"))
    parser.add_argument("--db", type=Path, default=Path("data/facts.sqlite"))
    args = parser.parse_args(argv)

    companies = {c["ticker"]: c for c in json.loads(args.companies.read_text("utf-8"))}
    splits = json.loads(args.splits_file.read_text("utf-8"))
    client = SecClient.from_env()
    store = FactStore(args.db)  # build the fact database first: it says how years are named
    for split in args.splits:
        for ticker in splits[split]:
            company = companies[ticker]
            tens = [f for f in company["recent_annual_filings"] if f["form"] == "10-K"]
            chunks = []
            for filing in tens[: args.filings]:
                doc = filing_document(client, company["cik"], filing["accession"])
                fy = fiscal_year_label(filing["report_date"]) + naming_offset(store, company["cik"])
                chunks += build_chunks(doc, ticker, filing["accession"], fy)
            write_chunks(chunks, args.out_dir / f"{ticker}.jsonl")
            items = Counter(c.item for c in chunks)
            print(
                f"{split:12s} {ticker:5s} {len(chunks):5d} chunks | Item 7: {items.get('7', 0):4d}"
                f" | no item: {items.get('', 0):4d}"
            )
    print(f"({client.requests_made} SEC requests)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
