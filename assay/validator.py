"""The whole product in one call: paragraph in, decision out, every decision on record.

    validator.validate("o1", text, company="Apple", fiscal_year=2025)

What it does with the text:
  1. Dollar figures: the number pipeline extracts them and compares each with the value filed
     with the SEC (exact), and checks the paragraph does not contradict itself.
  2. Every other sentence: checked as a prose claim against the named company's filing by the
     cascade (local model first, judge to confirm). Sentences that already carry a checked
     dollar figure are not checked twice.
  3. One decision for the whole paragraph:
        BLOCK  something is contradicted by the filings or by the paragraph itself
        FLAG   something could not be backed (a person should look)
        PASS   every claim was checked and backed
     The worst claim decides; nothing is averaged.
  4. One audit entry, hash-chained, holding the decision and every finding but not the text.

Prose needs to know WHICH filing to read, so company and fiscal year are inputs. Without
them prose sentences cannot be checked and the paragraph is flagged, never passed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from assay.core.audit import AuditLog, text_hash
from assay.core.interfaces import Policy, Verifier
from assay.core.types import Claim, ClaimType, Finding, FindingLabel, Verdict
from assay.corpus.filings import split_sentences
from assay.pipeline import Pipeline, Report
from assay.verify.textual import FilingTextSource

MIN_WORDS = 6  # shorter fragments are headings and connectors, not claims


@dataclass
class ValidatorReport:
    verdict: Verdict
    numeric: Report
    prose: list[Finding]
    skipped_sentences: int
    audit_entry: dict[str, Any] | None = None
    notes: list[str] = field(default_factory=list)


class Validator:
    def __init__(
        self,
        numeric: Pipeline,
        prose_source: FilingTextSource,
        prose_checker: Verifier,
        policy: Policy,
        audit: AuditLog | None = None,
        versions: dict[str, Any] | None = None,
    ) -> None:
        self.numeric = numeric
        self.prose_source = prose_source
        self.prose_checker = prose_checker
        self.policy = policy
        self.audit = audit
        self.versions = versions or {}

    def validate(
        self,
        output_id: str,
        text: str,
        company: str | None = None,
        fiscal_year: int | None = None,
    ) -> ValidatorReport:
        numeric = self.numeric.validate(output_id, text)
        covered = [c.span for c in numeric.claims if c.span is not None]
        prose: list[Finding] = []
        skipped = 0
        cursor = 0
        for sentence in split_sentences(text):
            start = text.find(sentence, cursor)
            cursor = start + len(sentence) if start >= 0 else cursor
            if len(sentence.split()) < MIN_WORDS:
                continue
            if any(s.start < start + len(sentence) and start < s.end for s in covered):
                skipped += 1  # already checked exactly as a dollar figure
                continue
            claim_id = f"{output_id}#s{len(prose)}"
            if company is None or fiscal_year is None:
                prose.append(_cannot_check(claim_id, "no company or fiscal year given"))
                continue
            lead = f"According to {company}'s annual report for fiscal {fiscal_year}: "
            claim = Claim(
                id=claim_id,
                text=lead + sentence,
                type=ClaimType.TEXTUAL,
                entity=company,
                period=f"fiscal {fiscal_year}",
            )
            prose.append(self.prose_checker.verify(claim, self.prose_source.retrieve(claim)))

        verdict = self.policy.decide([*numeric.findings, *prose])
        entry = self._record(output_id, text, numeric, prose, verdict) if self.audit else None
        return ValidatorReport(verdict, numeric, prose, skipped, entry)

    def _record(
        self, output_id: str, text: str, numeric: Report, prose: list[Finding], verdict: Verdict
    ) -> dict[str, Any]:
        assert self.audit is not None

        def row(f: Finding, kind: str) -> dict[str, Any]:
            return {
                "claim": f.claim_id, "kind": kind, "verifier": f.verifier, "label": f.label.value,
                "score": round(f.score, 4), "evidence": list(f.evidence_ids),
                "error_type": str(f.error_type) if f.error_type else None,
                "why": f.rationale[:200],
            }  # fmt: skip

        return self.audit.append(
            {
                "output_id": output_id,
                "input_sha256": text_hash(text),  # the text itself is not stored
                "decision": verdict.decision.value,
                "risk": round(verdict.output_risk, 4),
                "policy": verdict.thresholds_version,
                "findings": [row(f, "numeric") for f in numeric.findings]
                + [row(f, "prose") for f in prose],
                "extraction_issues": numeric.issues,
                "versions": self.versions,
            }
        )


def _cannot_check(claim_id: str, why: str) -> Finding:
    return Finding(
        claim_id=claim_id,
        verifier="validator",
        label=FindingLabel.NOT_FOUND,
        score=0.0,
        rationale=why,
    )
