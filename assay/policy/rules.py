"""A transparent decision rule: findings in, PASS / FLAG / BLOCK out.

This is a deliberately simple placeholder policy:
  * any CONTRADICTED claim            -> BLOCK (a checked fact is wrong)
  * any unchecked claim or issue      -> FLAG  (a human should look)
  * everything checked and supported  -> PASS
Thresholds from calibration (Phase 4) will replace the fixed rule for model-scored
findings. For exact numeric checks a fixed rule is appropriate.

Output risk is the largest per-claim risk (one wrong number ruins a report), never
the average.
"""

from __future__ import annotations

from collections.abc import Sequence

from assay.core.types import Decision, Finding, FindingLabel, Verdict


class RulePolicy:
    version = "rule-v1"

    def __init__(self, version: str | None = None) -> None:
        if version:
            self.version = version  # e.g. records the calibrated threshold in every verdict

    def decide(self, findings: Sequence[Finding]) -> Verdict:
        if not findings:
            return Verdict(
                decision=Decision.FLAG,
                output_risk=1.0,
                findings=(),
                thresholds_version=self.version,
            )
        risk = max(1.0 - f.score for f in findings)
        labels = {f.label for f in findings}
        if FindingLabel.CONTRADICTED in labels:
            decision = Decision.BLOCK
        elif labels != {FindingLabel.SUPPORTED}:
            decision = Decision.FLAG
        else:
            decision = Decision.PASS
        return Verdict(
            decision=decision,
            output_risk=risk,
            findings=tuple(findings),
            thresholds_version=self.version,
        )
