import pytest

from assay.core.types import ClaimType
from assay.eval.external import as_claim, average_precision, vitaminc_metrics, wikibio_metrics
from assay.verify.textual import claim_sentence


def test_average_precision_is_one_when_every_positive_ranks_first() -> None:
    assert average_precision([0.9, 0.8, 0.2, 0.1], [True, True, False, False]) == 1.0


def test_average_precision_penalises_a_positive_ranked_low() -> None:
    # positives at ranks 1 and 3: (1/1 + 2/3) / 2
    value = average_precision([0.9, 0.8, 0.7], [True, False, True])
    assert value == pytest.approx((1 + 2 / 3) / 2)


def test_average_precision_with_no_positives_is_none() -> None:
    assert average_precision([0.5], [False]) is None


def test_external_sentences_keep_their_own_colons_through_the_lead_in() -> None:
    claim = as_claim("The vote was close: 51 to 49.", "x")
    assert claim.type is ClaimType.TEXTUAL
    assert claim_sentence(claim.text) == "The vote was close: 51 to 49."


def test_vitaminc_three_way_and_binary_scores() -> None:
    rows = [
        {"gt": "SUPPORTS", "pred": "supported", "score": 0.9},
        {"gt": "SUPPORTS", "pred": "not_found", "score": 0.4},
        {"gt": "REFUTES", "pred": "contradicted", "score": 0.1},
        {"gt": "REFUTES", "pred": "supported", "score": 0.8},
        {"gt": "NOT ENOUGH INFO", "pred": "not_found", "score": 0.2},
    ]
    m = vitaminc_metrics(rows)
    assert m["three_way_accuracy"] == 3 / 5
    assert m["binary_accuracy_supported_vs_not"] == 3 / 5  # rows 1, 3 and 5 are right
    assert m["recall_by_label"]["REFUTES"] == 0.5


def test_wikibio_scores_flag_the_non_factual_sentences() -> None:
    rows = [
        {"annotation": "accurate", "pred": "supported", "score": 0.95},
        {"annotation": "accurate", "pred": "supported", "score": 0.90},
        {"annotation": "major_inaccurate", "pred": "not_found", "score": 0.10},
        {"annotation": "major_inaccurate", "pred": "supported", "score": 0.60},
        {"annotation": "minor_inaccurate", "pred": "not_found", "score": 0.30},
    ]
    m = wikibio_metrics(rows)
    major = m["major_vs_rest"]  # minor errors count as "not major" here
    assert major["positives"] == 2 and major["base_rate"] == 2 / 5
    assert major["recall"] == 0.5 and major["auroc"] == pytest.approx(5 / 6)
    both = m["any_inaccuracy_vs_accurate"]
    assert both["positives"] == 3 and both["precision"] == 1.0
