"""The local models need PyTorch and a download, so these tests cover the logic around
them using stand-in scores. A separate manual check runs the real models."""

import tempfile
from decimal import Decimal  # noqa: F401

from assay.core.types import Claim, ClaimType, Evidence, FindingLabel
from assay.verify.local import HHEMVerifier, NLIVerifier


def claim() -> Claim:
    return Claim(
        id="c", text="According to Alpha's annual report for fiscal 2025: Sales rose 6%.",
        type=ClaimType.TEXTUAL, entity="Alpha", period="fiscal 2025",
    )  # fmt: skip


EVIDENCE = [Evidence(id="e0", kind="text", content="Sales rose 6%. Costs fell.")]


def test_hhem_labels_follow_the_threshold_and_never_say_contradicted() -> None:
    v = HHEMVerifier(threshold=0.5, cache_dir=tempfile.mkdtemp())
    v.score = lambda premise, hypothesis: 0.9  # type: ignore[method-assign]
    assert v.verify(claim(), EVIDENCE).label is FindingLabel.SUPPORTED
    v.score = lambda premise, hypothesis: 0.1  # type: ignore[method-assign]
    low = v.verify(claim(), EVIDENCE)
    assert low.label is FindingLabel.NOT_FOUND and low.score == 0.1


def test_hhem_with_no_passages_is_not_found_without_loading_a_model() -> None:
    v = HHEMVerifier(cache_dir=tempfile.mkdtemp())
    assert v.verify(claim(), []).label is FindingLabel.NOT_FOUND
    assert v._model is None


def test_nli_decision_rule_entail_then_contradict_then_unknown() -> None:
    v = NLIVerifier(cache_dir=tempfile.mkdtemp())
    for (entail, contra), expected in {
        (0.9, 0.05): FindingLabel.SUPPORTED,
        (0.2, 0.7): FindingLabel.CONTRADICTED,
        (0.2, 0.3): FindingLabel.NOT_FOUND,
        (0.8, 0.9): FindingLabel.SUPPORTED,  # entailment wins a tie of evidence
    }.items():
        v.probabilities = lambda p, h, e=entail, c=contra: (e, c)  # type: ignore[method-assign]
        assert v.verify(claim(), EVIDENCE).label is expected


def test_nli_takes_the_strongest_sentence_not_the_average() -> None:
    v = NLIVerifier(cache_dir=tempfile.mkdtemp())
    scores = iter([(0.05, 0.1), (0.95, 0.01), (0.1, 0.2)])
    v.probabilities = lambda p, h: next(scores)  # type: ignore[method-assign]
    evidence = [Evidence(id="e", kind="text", content="One. Two sentence here. Three here too.")]
    assert v.verify(claim(), evidence).label is FindingLabel.SUPPORTED


def test_nli_needs_every_sentence_of_a_compound_claim_to_be_backed() -> None:
    v = NLIVerifier(cache_dir=tempfile.mkdtemp())
    two = Claim(
        id="c", text="According to Alpha's annual report for fiscal 2025: Sales rose 6%. Costs fell 2%.",
        type=ClaimType.TEXTUAL, entity="Alpha", period="fiscal 2025",
    )  # fmt: skip
    evidence = [Evidence(id="e", kind="text", content="Sales rose 6% in 2025. Costs were flat.")]
    scores = {"Sales rose 6%.": (0.95, 0.01), "Costs fell 2%.": (0.1, 0.8)}
    v.probabilities = lambda premise, hypothesis: scores[hypothesis]  # type: ignore[method-assign]
    assert (
        v.verify(two, evidence).label is FindingLabel.CONTRADICTED
    )  # one backed, one contradicted
    scores["Costs fell 2%."] = (0.9, 0.02)
    assert v.verify(two, evidence).label is FindingLabel.SUPPORTED
    scores["Costs fell 2%."] = (0.1, 0.2)
    assert v.verify(two, evidence).label is FindingLabel.NOT_FOUND  # one backed, one unknown
