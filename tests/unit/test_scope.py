import json
import tempfile

from assay.core.types import Decision, FindingLabel
from assay.llm import Budget, DiskCache, FakeBackend, LLMClient
from assay.verify.numeric import CompanyResolver, FactBookSource, NumericVerifier
from assay.verify.scope import ScopeCheck, ScopedNumericVerifier
from tests.unit.test_validator import FIGURE, NAMES, build, make_index, text_with


def scope_saying(answer: str) -> ScopeCheck:
    client = LLMClient(
        FakeBackend(lambda r: answer), DiskCache(tempfile.mkdtemp()), Budget(max_calls=50)
    )
    return ScopeCheck(client, "fake")


def wrong_figure():  # type: ignore[no-untyped-def]
    validator, _ = build(figure="$99.0 billion")
    claim = validator.numeric.extractor.extract("o", text_with("$99.0 billion")).claims[0]
    evidence = FactBookSource(make_index(), CompanyResolver(NAMES)).retrieve(claim)
    return claim, evidence


def check(answer: str) -> FindingLabel:
    claim, evidence = wrong_figure()
    return (
        ScopedNumericVerifier(NumericVerifier(), scope_saying(answer)).verify(claim, evidence).label
    )


def test_a_wrong_company_total_stays_contradicted() -> None:
    assert check(json.dumps({"kind": "total"})) is FindingLabel.CONTRADICTED


def test_a_segment_or_change_figure_is_unjudged_never_supported() -> None:
    for kind in ("part", "change", "other_measure"):
        assert check(json.dumps({"kind": kind})) is FindingLabel.NOT_FOUND


def test_an_unreadable_or_unknown_answer_keeps_the_stricter_finding() -> None:
    assert check("not json") is FindingLabel.CONTRADICTED
    assert check(json.dumps({"kind": "supported"})) is FindingLabel.CONTRADICTED


def downgrading_validator(judge: FindingLabel):  # type: ignore[no-untyped-def]
    validator, _ = build(figure="$99.0 billion", judge=judge)
    validator.numeric.verifier = ScopedNumericVerifier(
        NumericVerifier(), scope_saying(json.dumps({"kind": "part"}))
    )
    return validator


def test_an_unjudged_figure_passes_only_if_the_filing_text_backs_the_sentence() -> None:
    text = text_with("$99.0 billion")
    backed = downgrading_validator(FindingLabel.SUPPORTED).validate(
        "o", text, company="Alpha", fiscal_year=2025
    )
    assert backed.verdict.decision is Decision.PASS
    assert backed.resolved
    unbacked = downgrading_validator(FindingLabel.NOT_FOUND).validate(
        "o", text, company="Alpha", fiscal_year=2025
    )
    assert unbacked.verdict.decision is Decision.FLAG


def test_text_without_figures_can_pass_when_every_sentence_is_backed() -> None:
    validator, _ = build()

    class NoClaims:
        def extract(self, output_id: str, text: str):  # type: ignore[no-untyped-def]
            from assay.extract.extractor import ExtractionResult

            return ExtractionResult()

    validator.numeric.extractor = NoClaims()
    text = FIGURE.replace("$60.0 billion", "a great deal")
    out = validator.validate("o", text, company="Alpha", fiscal_year=2025)
    assert out.verdict.decision is Decision.PASS
