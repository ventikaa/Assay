from typing import Any

from assay.eval.labels import sample, score, verdicts

TEXT = "Revenue was strong across every region this year. Costs fell because of new suppliers."
NOTE: dict[str, Any] = {
    "id": "KO-1",
    "writer": "w",
    "ticker": "KO",
    "year": "2025",
    "text": TEXT,
    "excerpts": "passage",
}
FIRST, SECOND = TEXT.split(". ")[0] + ".", TEXT.split(". ")[1]
RESULT: dict[str, Any] = {
    "note": "KO-1",
    "writer": "w",
    "figures": [],
    "prose": [
        {"sentence": FIRST, "label": "supported"},
        {"sentence": SECOND, "label": "not_found"},
    ],
}


def test_sample_carries_no_verdict() -> None:
    items = sample([NOTE], [RESULT], size=10, seed=1)
    assert len(items) == 2
    assert not {"label", "passed", "verdict", "assay_passed"} & set(items[0])


def test_score_counts_both_kinds_of_mistake_and_skips_unsure() -> None:
    items = sample([NOTE], [RESULT], size=10, seed=1)
    passed = verdicts([NOTE], [RESULT])
    wrong = {
        i["id"]: {"label": "conflicts" if i["sentence"] == FIRST else "supported"} for i in items
    }
    report = score(items, wrong, passed)
    assert report["assay"]["wrong_caught"] == 0.0
    assert report["assay"]["correct_flagged"] == 1.0
    assert len(report["disagreements"]) == 2
    unsure = {i["id"]: {"label": "unsure"} for i in items}
    assert score(items, unsure, passed)["assay"]["wrong"] == 0
