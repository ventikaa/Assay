import json
import tempfile
from pathlib import Path

from assay.core.audit import AuditLog, text_hash
from assay.core.types import Claim, Decision, Finding, FindingLabel
from assay.extract.extractor import LLMExtractor
from assay.llm import Budget, DiskCache, FakeBackend, LLMClient
from assay.pipeline import Pipeline
from assay.policy.rules import RulePolicy
from assay.validator import Validator
from assay.verify.cascade import CascadeVerifier
from assay.verify.consistency import ConsistencyChecker
from assay.verify.numeric import CompanyResolver, FactBookSource, NumericVerifier
from assay.verify.textual import FilingTextSource
from tests.unit.test_prose import tiny_filings
from tests.unit.test_verifier import NAMES, make_index

FIGURE = "Alpha reported revenue of $60.0 billion in fiscal 2024."
PROSE = "The mood across the business was lovely throughout the whole year."
TEXT = f"{FIGURE} {PROSE}"


class Stub:
    def __init__(self, label: FindingLabel, score: float) -> None:
        self.name, self.label, self.score = "stub", label, score

    def verify(self, claim: Claim, evidence: object) -> Finding:
        return Finding(
            claim_id=claim.id, verifier="stub", label=self.label, score=self.score, rationale="stub"
        )


def build(
    figure: str = "$60.0 billion", local: float = 0.9, judge: FindingLabel = FindingLabel.SUPPORTED
):
    def responder(req):  # type: ignore[no-untyped-def]
        return json.dumps({"claims": [{
            "quote": FIGURE.replace("$60.0 billion", figure), "company": "Alpha", "metric": "revenue",
            "period_text": "fiscal 2024", "amount_text": figure}]})  # fmt: skip

    index = make_index()
    resolver = CompanyResolver(NAMES)
    client = LLMClient(FakeBackend(responder), DiskCache(tempfile.mkdtemp()), Budget(max_calls=100))
    numeric = Pipeline(
        LLMExtractor(client, "fake"), FactBookSource(index, resolver), NumericVerifier(),
        RulePolicy(), consistency=ConsistencyChecker(resolver, index),
    )  # fmt: skip
    cascade = CascadeVerifier(Stub(FindingLabel.SUPPORTED, local), Stub(judge, 1.0), tau=0.5)
    audit = AuditLog(Path(tempfile.mkdtemp()) / "audit.jsonl")
    validator = Validator(
        numeric, FilingTextSource(tiny_filings(), resolver), cascade, RulePolicy("rule-v1+tau=0.5"),
        audit, {"tau": 0.5},
    )  # fmt: skip
    return validator, audit


def text_with(figure: str) -> str:
    return TEXT.replace("$60.0 billion", figure)


def test_everything_backed_passes_and_the_figure_sentence_is_not_checked_twice() -> None:
    validator, _ = build()
    out = validator.validate("o1", TEXT, company="Alpha", fiscal_year=2025)
    assert out.verdict.decision is Decision.PASS
    assert out.skipped_sentences == 1  # the figure sentence was handled as a number
    assert len(out.prose) == 1


def test_a_wrong_figure_blocks_the_whole_paragraph() -> None:
    validator, _ = build(figure="$99.0 billion")
    out = validator.validate("o1", text_with("$99.0 billion"), company="Alpha", fiscal_year=2025)
    assert out.verdict.decision is Decision.BLOCK


def test_a_prose_sentence_the_local_model_cannot_back_flags_the_paragraph() -> None:
    validator, _ = build(local=0.1)
    out = validator.validate("o1", TEXT, company="Alpha", fiscal_year=2025)
    assert out.verdict.decision is Decision.FLAG


def test_a_prose_sentence_the_judge_contradicts_blocks_the_paragraph() -> None:
    validator, _ = build(judge=FindingLabel.CONTRADICTED)
    assert (
        validator.validate("o1", TEXT, company="Alpha", fiscal_year=2025).verdict.decision
        is Decision.BLOCK
    )


def test_without_company_and_year_prose_cannot_be_checked_so_it_is_never_passed() -> None:
    validator, _ = build()
    out = validator.validate("o1", TEXT)
    assert out.verdict.decision is Decision.FLAG
    assert any("no company or fiscal year" in f.rationale for f in out.prose)


def test_every_decision_is_on_a_chain_that_verifies_and_holds_a_hash_not_the_text() -> None:
    validator, audit = build()
    for i in range(3):
        validator.validate(f"o{i}", TEXT, company="Alpha", fiscal_year=2025)
    assert AuditLog.verify(audit.path).ok
    raw = audit.path.read_text()
    assert "lovely" not in raw and text_hash(TEXT) in raw  # the text is not stored, its hash is
    entry = json.loads(raw.splitlines()[0])["record"]
    assert entry["decision"] == "pass" and entry["policy"] == "rule-v1+tau=0.5"
    assert any(f["kind"] == "prose" for f in entry["findings"])


def test_rewriting_a_recorded_decision_breaks_the_chain() -> None:
    validator, audit = build()
    validator.validate("o1", text_with("$60.0 billion"), company="Alpha", fiscal_year=2025)
    validator.validate("o2", TEXT, company="Alpha", fiscal_year=2025)
    lines = audit.path.read_text().splitlines()
    forged = json.loads(lines[0])
    forged["record"]["decision"] = "pass" if forged["record"]["decision"] != "pass" else "block"
    lines[0] = json.dumps(forged, sort_keys=True, separators=(",", ":"))
    audit.path.write_text("\n".join(lines) + "\n")
    result = AuditLog.verify(audit.path)
    assert not result.ok and result.first_bad_seq == 0
