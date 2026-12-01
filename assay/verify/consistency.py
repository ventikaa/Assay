"""Catching an output that disagrees with itself, without any filing.

If one paragraph says Apple's fiscal 2025 revenue was $416.2 billion and later says
it was $391.0 billion, at least one of those is wrong, and we know that without
looking anything up. This check finds such pairs: claims about the same company,
metric and fiscal year whose stated amounts cannot both be right once their
rounding is taken into account.

It cannot say WHICH of the two is wrong (the filings, via the numeric verifier, do
that), so both are flagged. It also cannot see inconsistencies it has no key for
(two claims about different periods, or a claim without a resolvable company).
"""

from __future__ import annotations

from collections.abc import Sequence

from assay.bench.generate import FactIndex
from assay.core.types import Claim, ErrorType, Finding, FindingLabel
from assay.verify.numeric import CompanyResolver
from assay.verify.periods import resolve_period


def _conflict(a: Claim, b: Claim) -> bool:
    if a.value is None or b.value is None or a.rounding_unit is None or b.rounding_unit is None:
        return False
    # two stated amounts can both be right only if their rounding intervals overlap
    return abs(a.value - b.value) > (a.rounding_unit + b.rounding_unit) / 2


class ConsistencyChecker:
    name = "consistency"

    def __init__(self, resolver: CompanyResolver, index: FactIndex) -> None:
        self.resolver = resolver
        self.index = index

    def check(self, claims: Sequence[Claim]) -> list[Finding]:
        groups: dict[tuple[str, str, int], list[Claim]] = {}
        for claim in claims:
            ticker = self.resolver.resolve(claim.entity)
            if ticker is None or claim.metric is None:
                continue
            year = resolve_period(claim.period, ticker, self.index)
            if year is None:
                continue
            groups.setdefault((ticker, claim.metric, year), []).append(claim)

        findings: list[Finding] = []
        for members in groups.values():
            for claim in members:
                partners = [o for o in members if o.id != claim.id and _conflict(claim, o)]
                if partners:
                    findings.append(
                        Finding(
                            claim_id=claim.id,
                            verifier=self.name,
                            label=FindingLabel.CONTRADICTED,
                            score=0.0,
                            rationale=(
                                f"states {claim.value} but {partners[0].id} states "
                                f"{partners[0].value} for the same company, metric and year"
                            ),
                            error_type=ErrorType.INTERNAL_INCONSISTENCY,
                        )
                    )
        return findings
