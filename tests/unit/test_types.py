from decimal import Decimal

import pytest
from pydantic import ValidationError

from assay.core import (
    Claim,
    ClaimType,
    Evidence,
    EvidenceSource,
    Finding,
    FindingLabel,
    Policy,
    Span,
    Verdict,
    Verifier,
)
from assay.core.types import Decision


def make_claim(**overrides: object) -> Claim:
    base: dict[str, object] = {
        "id": "c1",
        "text": "Revenue was $4.2 billion",
        "type": ClaimType.NUMERIC,
    }
    base.update(overrides)
    return Claim(**base)  # type: ignore[arg-type]


def test_claim_is_immutable() -> None:
    claim = make_claim()
    with pytest.raises(ValidationError):
        claim.text = "changed"  # type: ignore[misc]


def test_claim_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        make_claim(surprise="x")


def test_money_uses_decimal_not_float() -> None:
    claim = make_claim(value=Decimal("4200000000"), rounding_unit=Decimal("100000000"))
    assert isinstance(claim.value, Decimal)


def test_rounding_unit_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        make_claim(rounding_unit=Decimal("0"))


def test_span_end_cannot_precede_start() -> None:
    with pytest.raises(ValidationError):
        Span(start=10, end=5)


def test_finding_score_is_a_probability() -> None:
    with pytest.raises(ValidationError):
        Finding(claim_id="c1", verifier="v", label=FindingLabel.SUPPORTED, score=1.5)


def test_not_found_is_distinct_from_contradicted() -> None:
    assert FindingLabel.NOT_FOUND != FindingLabel.CONTRADICTED


def test_evidence_hash_is_stable_and_content_sensitive() -> None:
    a = Evidence(id="e1", kind="text", content="hello")
    b = Evidence(id="e2", kind="text", content="hello")
    c = Evidence(id="e3", kind="text", content="hello!")
    assert a.content_hash == b.content_hash
    assert a.content_hash != c.content_hash


def test_interfaces_accept_any_object_with_the_right_shape() -> None:
    class MyVerifier:
        name = "mine"

        def verify(self, claim: Claim, evidence: object) -> Finding:
            return Finding(
                claim_id=claim.id,
                verifier=self.name,
                label=FindingLabel.SUPPORTED,
                score=1.0,
            )

    class MyPolicy:
        def decide(self, findings: object) -> Verdict:
            return Verdict(decision=Decision.PASS, output_risk=0.0)

    class MySource:
        def retrieve(self, claim: Claim) -> list[Evidence]:
            return []

    assert isinstance(MyVerifier(), Verifier)
    assert isinstance(MyPolicy(), Policy)
    assert isinstance(MySource(), EvidenceSource)
