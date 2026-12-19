"""The whole validator in one place: text in, report out.

  extract claims -> find trusted evidence -> verify each claim -> decide

Fail closed everywhere: extraction problems and "no checkable claims" become
FLAG findings, never a silent PASS.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from assay.core.interfaces import EvidenceSource, Policy, Verifier
from assay.core.types import Claim, Finding, FindingLabel, Verdict
from assay.extract.extractor import Extractor
from assay.verify.consistency import ConsistencyChecker
from assay.verify.scope import TOTAL, ScopeCheck

NO_CLAIMS = "no checkable claims found"


@dataclass
class Report:
    output_id: str
    claims: list[Claim]
    findings: list[Finding]
    verdict: Verdict
    issues: list[str] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0


class Pipeline:
    def __init__(
        self,
        extractor: Extractor,
        source: EvidenceSource,
        verifier: Verifier,
        policy: Policy,
        consistency: ConsistencyChecker | None = None,
        scope: ScopeCheck | None = None,
    ) -> None:
        self.consistency = consistency
        self.scope = scope
        self.extractor = extractor
        self.source = source
        self.verifier = verifier
        self.policy = policy

    def validate(self, output_id: str, text: str) -> Report:
        extraction = self.extractor.extract(output_id, text)
        findings: list[Finding] = []
        for claim in extraction.claims:
            findings.append(self.verifier.verify(claim, self.source.retrieve(claim)))
        if self.consistency is not None:
            findings.extend(self._consistency(extraction.claims))
        for issue in extraction.issues:
            findings.append(_unchecked("extractor", output_id, issue))
        if not extraction.claims and not extraction.issues:
            findings.append(_unchecked("extractor", output_id, NO_CLAIMS))
        return Report(
            output_id=output_id,
            claims=extraction.claims,
            findings=findings,
            verdict=self.policy.decide(findings),
            issues=extraction.issues,
            input_tokens=extraction.input_tokens,
            output_tokens=extraction.output_tokens,
        )

    def _consistency(self, claims: list[Claim]) -> list[Finding]:
        """Only company-wide totals can contradict each other (a segment is not a total)."""
        assert self.consistency is not None
        found = self.consistency.check(claims)
        if self.scope is None or not found:
            return found
        flagged = {f.claim_id for f in found}
        not_totals = {c.id for c in claims if c.id in flagged and self.scope.kind(c) != TOTAL}
        return self.consistency.check([c for c in claims if c.id not in not_totals])


def _unchecked(verifier: str, output_id: str, reason: str) -> Finding:
    return Finding(
        claim_id=output_id,
        verifier=verifier,
        label=FindingLabel.NOT_FOUND,
        score=0.5,
        rationale=reason,
    )
