"""Checking dollar figures against trusted filed values. No language model involved.

Three parts, matching the three interfaces:
  CompanyResolver  turns the company name as written into a ticker (entity resolution)
  FactBookSource   the EvidenceSource: finds the trusted value for a claim, plus
                   "alternates" used only to explain a mismatch
  NumericVerifier  the Verifier: compares the claim to the trusted value using the
                   rounding interval, and diagnoses what kind of mistake it is

A claim is SUPPORTED if the trusted value lies within half a rounding unit of the
stated number. If there is no trusted value (unknown company, excluded year, metric
not covered) the finding is NOT_FOUND, which is different from CONTRADICTED: "I could
not check it" must never look like "it is wrong".
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from decimal import Decimal

from assay.bench.generate import FactIndex
from assay.bench.render import within_rounding
from assay.core.types import Claim, ErrorType, Evidence, Finding, FindingLabel
from assay.verify.periods import resolve_period

_SUFFIXES = {
    "inc", "corp", "corporation", "co", "company", "ltd", "plc", "the", "holdings", "holding",
}  # fmt: skip


def normalise_name(name: str) -> str:
    """'Procter & Gamble Co.' and 'procter and gamble' become the same key."""
    text = name.lower().replace("&", " and ")
    words = [w for w in re.split(r"[^a-z0-9]+", text) if w and w not in _SUFFIXES]
    return " ".join(words)


class CompanyResolver:
    """Maps a company name as written to a ticker. Unknown names resolve to None."""

    def __init__(self, names_by_ticker: Mapping[str, Iterable[str]]) -> None:
        self._lookup: dict[str, str] = {}
        for ticker, names in names_by_ticker.items():
            for name in (ticker, *names):
                self._lookup[normalise_name(name)] = ticker

    def resolve(self, name: str | None) -> str | None:
        if not name:
            return None
        return self._lookup.get(normalise_name(name))


class FactBookSource:
    def __init__(self, index: FactIndex, resolver: CompanyResolver) -> None:
        self.index = index
        self.resolver = resolver

    def retrieve(self, claim: Claim) -> list[Evidence]:
        ticker = self.resolver.resolve(claim.entity)
        if ticker is None or claim.metric is None:
            return []
        year = resolve_period(claim.period, ticker, self.index)
        if year is None:
            return []
        primary = self.index.get(ticker, claim.metric, year)
        if primary is None:
            return []
        evidence = [
            self._evidence(primary.ticker, claim.metric, year, primary.value, "primary", primary)
        ]
        for other_year, value in self.index.years(ticker, claim.metric).items():
            if other_year != year:
                evidence.append(self._evidence(ticker, claim.metric, other_year, value, "alt_year"))
        for other in self.index.tickers():
            if other == ticker:
                continue
            match = self.index.get(other, claim.metric, year)
            if match is not None:
                evidence.append(
                    self._evidence(other, claim.metric, year, match.value, "alt_entity")
                )
        return evidence

    @staticmethod
    def _evidence(
        ticker: str, metric: str, year: int, value: Decimal, role: str, ref: object | None = None
    ) -> Evidence:
        locator = {
            "role": role,
            "ticker": ticker,
            "metric": metric,
            "fiscal_year": str(year),
            "value": str(value),
        }
        if ref is not None:
            for attr in ("concept", "accession", "period_end"):
                locator[attr] = str(getattr(ref, attr, ""))
        return Evidence(
            id=f"{role}:{ticker}:{metric}:{year}",
            kind="xbrl",
            content=f"{ticker} {metric} fiscal {year} = {value}",
            locator=locator,
        )


class NumericVerifier:
    name = "numeric"

    def verify(self, claim: Claim, evidence: Sequence[Evidence]) -> Finding:
        if claim.value is None or claim.rounding_unit is None:
            return Finding(
                claim_id=claim.id,
                verifier=self.name,
                label=FindingLabel.NOT_FOUND,
                score=0.5,
                rationale="claim has no parsed amount",
            )
        primary = next((e for e in evidence if e.locator.get("role") == "primary"), None)
        if primary is None:
            return Finding(
                claim_id=claim.id,
                verifier=self.name,
                label=FindingLabel.NOT_FOUND,
                score=0.5,
                rationale="no trusted value for this company, metric and year",
            )
        truth = Decimal(primary.locator["value"])
        if within_rounding(claim.value, claim.rounding_unit, truth):
            return Finding(
                claim_id=claim.id,
                verifier=self.name,
                label=FindingLabel.SUPPORTED,
                score=1.0,
                evidence_ids=(primary.id,),
                rationale=f"stated {claim.value} matches filed {truth}",
            )
        error_type, why = self._diagnose(claim, evidence, truth)
        return Finding(
            claim_id=claim.id,
            verifier=self.name,
            label=FindingLabel.CONTRADICTED,
            score=0.0,
            evidence_ids=(primary.id,),
            rationale=f"stated {claim.value} but filed value is {truth}; {why}",
            error_type=error_type,
        )

    @staticmethod
    def _diagnose(
        claim: Claim, evidence: Sequence[Evidence], truth: Decimal
    ) -> tuple[ErrorType, str]:
        assert claim.value is not None and claim.rounding_unit is not None
        for e in evidence:
            if e.locator.get("role") == "alt_year" and within_rounding(
                claim.value, claim.rounding_unit, Decimal(e.locator["value"])
            ):
                return ErrorType.TEMPORAL_ERROR, f"matches fiscal {e.locator['fiscal_year']}"
        for e in evidence:
            if e.locator.get("role") == "alt_entity" and within_rounding(
                claim.value, claim.rounding_unit, Decimal(e.locator["value"])
            ):
                return ErrorType.MISATTRIBUTION, f"matches {e.locator['ticker']}'s value"
        factors = (Decimal(10), Decimal(1000)) if claim.unit == "USD/shares" else (Decimal(1000),)
        for factor in factors:
            for candidate in (truth * factor, truth / factor):
                if within_rounding(claim.value, claim.rounding_unit, candidate):
                    return ErrorType.INCORRECT_NUMBER, f"off by a factor of {factor}"
        return ErrorType.INCORRECT_NUMBER, "matches no other known value"
