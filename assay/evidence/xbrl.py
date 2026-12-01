"""A local database of SEC XBRL facts.

XBRL is the machine-readable tagging of numbers in SEC filings. The SEC publishes,
per company, one big JSON file ("company facts") holding every tagged number the
company ever filed. We load those files into SQLite so that later lookups ("what
was revenue for the year ended Sept 27 2025?") are local, instant and exact.

Key ideas, in plain words:
  * A **fact** is one tagged value: a concept (like "Revenues"), a unit (USD), a
    period, and the filing it appeared in.
  * A **duration** fact covers a stretch of time (revenue for a year; it has a
    start and an end). An **instant** fact is a snapshot on one day (total assets;
    it has only an end).
  * The same fact usually appears in several filings (this year's 10-K and next
    year's comparison column), so we keep every row and the filing it came from.
  * Values are stored as text and read back as `Decimal`, so nothing is rounded.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

from assay.evidence.sec import SecClient, cik10

COMPANYFACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json"
TAXONOMIES = ("us-gaap", "dei")

SCHEMA = """
CREATE TABLE IF NOT EXISTS facts (
    cik TEXT NOT NULL,
    taxonomy TEXT NOT NULL,
    concept TEXT NOT NULL,
    unit TEXT NOT NULL,
    start TEXT,
    end TEXT NOT NULL,
    val TEXT NOT NULL,
    accn TEXT,
    fy INTEGER,
    fp TEXT,
    form TEXT,
    filed TEXT,
    frame TEXT
);
CREATE INDEX IF NOT EXISTS idx_facts_lookup ON facts (cik, taxonomy, concept, unit, end);
"""


@dataclass(frozen=True)
class Fact:
    cik: str
    taxonomy: str
    concept: str
    unit: str
    start: str | None
    end: str
    val: Decimal
    accn: str | None
    fy: int | None
    fp: str | None
    form: str | None
    filed: str | None
    frame: str | None

    @property
    def is_duration(self) -> bool:
        return self.start is not None

    @property
    def duration_days(self) -> int | None:
        """Length of the period in days, or None for an instant fact."""
        if self.start is None:
            return None
        return (date.fromisoformat(self.end) - date.fromisoformat(self.start)).days


def is_annual_length(days: int | None) -> bool:
    """A fiscal year is about 365 days, but 52/53-week years run 364 or 371."""
    return days is not None and 350 <= days <= 380


class FactStore:
    def __init__(self, path: str | Path = ":memory:") -> None:
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(str(path))
        self._db.executescript(SCHEMA)

    def close(self) -> None:
        self._db.close()

    def ingest_companyfacts(self, cik: str, data: dict[str, Any]) -> int:
        """Replace everything stored for this company with the given SEC file. Returns row count."""
        cik = cik10(cik)
        rows: list[tuple[Any, ...]] = []
        for taxonomy in TAXONOMIES:
            for concept, body in data.get("facts", {}).get(taxonomy, {}).items():
                for unit, entries in body.get("units", {}).items():
                    for entry in entries:
                        if "end" not in entry or "val" not in entry:
                            continue
                        rows.append(
                            (
                                cik,
                                taxonomy,
                                concept,
                                unit,
                                entry.get("start"),
                                entry["end"],
                                str(entry["val"]),
                                entry.get("accn"),
                                entry.get("fy"),
                                entry.get("fp"),
                                entry.get("form"),
                                entry.get("filed"),
                                entry.get("frame"),
                            )
                        )
        with self._db:  # one transaction: all-or-nothing
            self._db.execute("DELETE FROM facts WHERE cik = ?", (cik,))
            self._db.executemany("INSERT INTO facts VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
        return len(rows)

    def count(self, cik: str | None = None) -> int:
        if cik is None:
            row = self._db.execute("SELECT COUNT(*) FROM facts").fetchone()
        else:
            row = self._db.execute(
                "SELECT COUNT(*) FROM facts WHERE cik = ?", (cik10(cik),)
            ).fetchone()
        return int(row[0])

    def lookup(
        self,
        cik: str,
        concept: str,
        unit: str | None = None,
        taxonomy: str = "us-gaap",
    ) -> list[Fact]:
        sql = "SELECT * FROM facts WHERE cik = ? AND taxonomy = ? AND concept = ?"
        params: list[Any] = [cik10(cik), taxonomy, concept]
        if unit is not None:
            sql += " AND unit = ?"
            params.append(unit)
        sql += " ORDER BY end, filed"
        return [
            Fact(
                cik=r[0],
                taxonomy=r[1],
                concept=r[2],
                unit=r[3],
                start=r[4],
                end=r[5],
                val=Decimal(r[6]),
                accn=r[7],
                fy=r[8],
                fp=r[9],
                form=r[10],
                filed=r[11],
                frame=r[12],
            )
            for r in self._db.execute(sql, params)
        ]

    def annual_concept_coverage(
        self, cik: str, concepts: Iterable[str], unit: str = "USD"
    ) -> dict[str, int]:
        """For each concept, how many distinct annual (year-length) periods have data."""
        coverage: dict[str, int] = {}
        for concept in concepts:
            periods = {
                (f.start, f.end)
                for f in self.lookup(cik, concept, unit)
                if f.is_duration and is_annual_length(f.duration_days)
            }
            coverage[concept] = len(periods)
        return coverage


def build(
    client: SecClient,
    store: FactStore,
    companies: Sequence[dict[str, Any]],
) -> dict[str, int]:
    """Download (cached) and ingest company facts. Returns {ticker: rows loaded}."""
    loaded: dict[str, int] = {}
    for company in companies:
        data = client.get_json(COMPANYFACTS_URL.format(cik10=cik10(company["cik"])))
        loaded[company["ticker"]] = store.ingest_companyfacts(company["cik"], data)
    return loaded


REVENUE_CANDIDATES = (
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "SalesRevenueNet",
    "SalesRevenueGoodsNet",
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the local XBRL fact database")
    parser.add_argument("--companies", type=Path, default=Path("bench/companies.json"))
    parser.add_argument("--splits", type=Path, default=Path("bench/splits.json"))
    parser.add_argument("--db", type=Path, default=Path("data/facts.sqlite"))
    args = parser.parse_args(argv)

    companies = json.loads(args.companies.read_text(encoding="utf-8"))
    splits = json.loads(args.splits.read_text(encoding="utf-8"))
    client = SecClient.from_env()
    store = FactStore(args.db)
    loaded = build(client, store, companies)

    print(f"{'ticker':6s} {'split':12s} {'facts':>9s}")
    split_of = {t: name for name, tickers in splits.items() if name != "_note" for t in tickers}
    for company in companies:
        t = company["ticker"]
        print(f"{t:6s} {split_of.get(t, '?'):12s} {loaded[t]:9d}")

    # Rule from decision 0002: build the tag-alias table from dev, then calibration.
    # Test companies are NOT inspected here.
    print("\nAnnual revenue-concept coverage (dev and calibration companies only):")
    for company in companies:
        if split_of.get(company["ticker"]) not in ("dev", "calibration"):
            continue
        coverage = store.annual_concept_coverage(company["cik"], REVENUE_CANDIDATES)
        shown = ", ".join(f"{c}={n}" for c, n in coverage.items() if n)
        print(f"  {company['ticker']:5s} {shown or 'none of the candidates'}")
    print(f"\nsaved {args.db} ({store.count()} facts, {client.requests_made} new SEC requests)")
    store.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
