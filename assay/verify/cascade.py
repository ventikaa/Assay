"""The production checker for prose claims: a free local model first, a judge to confirm.

Decision path for one claim:
  1. The local NLI model scores how strongly the evidence entails the claim (0 to 1).
  2. Below the threshold tau: the claim is "not backed". It is flagged for a person; the
     judge is never asked and nothing is called contradicted (NLI's "contradiction" fires
     on text that is merely unrelated, so it is not trusted).
  3. At or above tau: a judge reads the claim part by part against retrieved evidence.
     Its verdict stands: supported, contradicted, or not enough information.

So a claim is passed only if BOTH the local model and the judge back it. tau is chosen on
calibration data (see assay.core.conformal) to cap how often a wrong claim gets through.
"""

from __future__ import annotations

from collections.abc import Sequence

from assay.core.interfaces import Verifier
from assay.core.types import Claim, Evidence, Finding, FindingLabel


class CascadeVerifier:
    def __init__(self, local: Verifier, judge: Verifier, tau: float) -> None:
        self.local = local
        self.judge = judge
        self.tau = tau
        self.name = f"cascade(tau={tau})"
        self.judge_calls = 0
        self.claims_seen = 0

    def verify(self, claim: Claim, evidence: Sequence[Evidence]) -> Finding:
        self.claims_seen += 1
        first = self.local.verify(claim, evidence)
        if first.score < self.tau:
            return Finding(
                claim_id=claim.id,
                verifier=self.name,
                label=FindingLabel.NOT_FOUND,
                score=first.score,
                evidence_ids=first.evidence_ids,
                rationale=(
                    f"local model {first.score:.2f} < tau {self.tau}: not backed (route: local)"
                ),
            )
        self.judge_calls += 1
        second = self.judge.verify(claim, evidence)
        return Finding(
            claim_id=claim.id,
            verifier=self.name,
            label=second.label,
            score=min(first.score, second.score),
            evidence_ids=second.evidence_ids or first.evidence_ids,
            rationale=f"local {first.score:.2f}; judge: {second.rationale} (route: judge)",
            error_type=second.error_type,
        )

    @property
    def share_sent_to_judge(self) -> float:
        return self.judge_calls / self.claims_seen if self.claims_seen else 0.0
