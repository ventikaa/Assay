"""The fact book: trusted (company, metric, fiscal year, value) records.

This is the ground truth the benchmark is built from. It must be right, so the
resolver is cautious: a period is **excluded** (not guessed) when the data is
ambiguous or has been restated. Excluded periods are counted and reported, never
silently dropped.

Resolution steps for one company and one metric:
  1. Find the company's fiscal years: annual-length periods under anchor concepts.
  2. For each fiscal year, look at each candidate concept in priority order.
  3. A concept's value for that year may appear in several filings. If those
     filings disagree, the number was restated: mark the year RESTATED.
  4. If a later (lower-priority) concept also has a value and it disagrees with
     the chosen one, mark the year AMBIGUOUS.
  5. A year with no value under any concept is MISSING.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from assay.bench.metrics import ANCHOR_CONCEPTS, METRICS, Metric
from assay.bench.periods import fiscal_year_label
from assay.evidence.xbrl import Fact, FactStore, is_annual_length

# Only annual reports count as evidence of a fiscal-year value. Other forms (proxy
# statements, 10-Qs) repeat numbers rounded or restated for other purposes, which
# would look like false disagreements.
ANNUAL_REPORT_FORMS = ("10-K", "10-K/A", "10-K405", "10-KT")


class Status(StrEnum):
    OK = "ok"
    MISSING = "missing"
    RESTATED = "restated"  # different filings report different values for the same period
    AMBIGUOUS = "ambiguous"  # two candidate concepts disagree


@dataclass(frozen=True)
class YearFact:
    cik: str
    metric: str
    fiscal_year: int
    period_start: str | None
    period_end: str
    status: Status
    value: Decimal | None  # set only when status is OK
    unit: str
    concept: str | None
    accession: str | None  # filing the value was taken from
    filed: str | None


def annual_periods(store: FactStore, cik: str) -> list[tuple[str, str]]:
    """The company's fiscal years as (start, end) pairs, oldest first."""
    seen: dict[str, str] = {}  # end -> start
    for concept in ANCHOR_CONCEPTS:
        for fact in store.lookup(cik, concept, "USD"):
            if fact.start and is_annual_length(fact.duration_days):
                seen.setdefault(fact.end, fact.start)
    return sorted((start, end) for end, start in seen.items())


def naming_offset(store: FactStore, cik: str) -> int:
    """How far the company's own year names sit from the end-date convention.

    Each annual report states which fiscal year it covers (the `fy` of its newest
    full-year facts). Home Depot calls the year ending February 2026 "fiscal 2025",
    so its offset is -1; most companies are 0. One filing can be mistagged, so the
    most common answer across all of them wins, and only a one-year shift is believed.
    """
    newest: dict[str, tuple[str, int]] = {}  # filing -> (latest year-end, fy it claims)
    for concept in ANCHOR_CONCEPTS:
        for f in store.lookup(cik, concept, "USD"):
            if f.form != "10-K" or f.fp != "FY" or f.fy is None or f.accn is None:
                continue
            if f.start and is_annual_length(f.duration_days):
                if f.accn not in newest or f.end > newest[f.accn][0]:
                    newest[f.accn] = (f.end, f.fy)
    offsets = Counter(fy - fiscal_year_label(end) for end, fy in newest.values())
    if not offsets:
        return 0
    offset, votes = offsets.most_common(1)[0]
    return offset if abs(offset) == 1 and votes * 2 > len(newest) else 0


def _latest_by_period(facts: list[Fact], metric: Metric, start: str, end: str) -> list[Fact]:
    annual = [f for f in facts if f.form in ANNUAL_REPORT_FORMS]
    if metric.kind == "duration":
        return [f for f in annual if f.start == start and f.end == end]
    return [f for f in annual if f.start is None and f.end == end]


def resolve_metric(
    store: FactStore,
    cik: str,
    metric_name: str,
    last_n_years: int | None = 6,
) -> list[YearFact]:
    metric = METRICS[metric_name]
    periods = annual_periods(store, cik)
    if last_n_years is not None:
        periods = periods[-last_n_years:]
    by_concept = {c: store.lookup(cik, c, metric.unit) for c in metric.concepts}
    results: list[YearFact] = []
    offset = naming_offset(store, cik)

    for start, end in periods:
        label = fiscal_year_label(end) + offset
        found: list[tuple[str, list[Fact]]] = []
        for concept in metric.concepts:
            matches = _latest_by_period(by_concept[concept], metric, start, end)
            if matches:
                found.append((concept, matches))

        def row(
            status: Status,
            value: Decimal | None = None,
            concept: str | None = None,
            fact: Fact | None = None,
            _label: int = label,
            _start: str = start,
            _end: str = end,
        ) -> YearFact:
            return YearFact(
                cik=cik,
                metric=metric_name,
                fiscal_year=_label,
                period_start=_start if metric.kind == "duration" else None,
                period_end=_end,
                status=status,
                value=value,
                unit=metric.unit,
                concept=concept,
                accession=fact.accn if fact else None,
                filed=fact.filed if fact else None,
            )

        if not found:
            results.append(row(Status.MISSING))
            continue

        chosen_concept, chosen_facts = found[0]
        newest = max(chosen_facts, key=lambda f: f.filed or "")
        if len({f.val for f in chosen_facts}) > 1:
            results.append(row(Status.RESTATED, None, chosen_concept, newest))
            continue
        if any(other_facts[0].val != newest.val for _, other_facts in found[1:]):
            results.append(row(Status.AMBIGUOUS, None, chosen_concept, newest))
            continue
        results.append(row(Status.OK, newest.val, chosen_concept, newest))
    return results


def coverage(rows: list[YearFact]) -> dict[Status, int]:
    counts = {status: 0 for status in Status}
    for r in rows:
        counts[r.status] += 1
    return counts
