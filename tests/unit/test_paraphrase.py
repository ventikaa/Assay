import json
import tempfile

import pytest

from assay.bench.paraphrase import (
    check_equivalence,
    check_rewrite,
    directions,
    numbers,
    paraphrase_claims,
    paraphrase_sentence,
    word_similarity,
)
from assay.bench.prose import ProseClaim, claim_text
from assay.llm import Budget, DiskCache, FakeBackend, LLMClient, LLMRequest

ORIGINAL = "Net sales increased $8.5 billion or 7.0% for fiscal 2026 compared to the prior year."


def test_numbers_ignore_commas_and_count_repeats() -> None:
    assert numbers("$1,372 million and 1372, then 5.5%") == {"1372": 2, "5.5": 1}


def test_directions_see_both_groups() -> None:
    assert directions("Sales rose but costs fell.") == {"up", "down"}
    assert directions("Revenue was $5 billion.") == set()


@pytest.mark.parametrize(
    ("rewrite", "problem"),
    [
        ("Sales for fiscal 2026 rose by $8.5 billion, or 7.0%, against the year before.", None),
        (
            "Sales for fiscal 2026 rose by $9.5 billion, or 7.0%, against the year before.",
            "numbers",
        ),
        (
            "Sales for fiscal 2026 fell by $8.5 billion, or 7.0%, against the year before.",
            "direction",
        ),
        (
            "Sales for fiscal 2026 came to $8.5 billion, or 7.0%, against the year before.",
            "direction",
        ),
        (ORIGINAL, "too close"),
        ("Sales rose $8.5 billion or 7.0% in fiscal 2026. Analysts were pleased.", "one sentence"),
        ("Up 8.5 7.0 2026.", "length"),
    ],
)
def test_rewrite_checks(rewrite: str, problem: str | None) -> None:
    result = check_rewrite(ORIGINAL, rewrite)
    if problem is None:
        assert result is None
    else:
        assert result is not None and problem in result


def test_a_flipped_sentence_must_keep_its_flipped_direction() -> None:
    flipped = "Net sales decreased $8.5 billion or 7.0% for fiscal 2026 compared to the prior year."
    assert (
        check_rewrite(
            flipped, "Sales fell by $8.5 billion, or 7.0%, in fiscal 2026 versus last year."
        )
        is None
    )
    assert "direction" in (
        check_rewrite(
            flipped, "Sales grew by $8.5 billion, or 7.0%, in fiscal 2026 versus last year."
        )
        or ""
    )


def test_word_similarity_is_one_for_identical_text() -> None:
    assert word_similarity("a b c", "A B C") == 1.0


def client_with(responder) -> LLMClient:  # type: ignore[no-untyped-def]
    return LLMClient(FakeBackend(responder), DiskCache(tempfile.mkdtemp()), Budget(max_calls=1000))


GOOD = json.dumps(
    {"rewrite": "Sales for fiscal 2026 rose by $8.5 billion, or 7.0%, against the year before."}
)


def test_a_good_rewrite_is_accepted_first_time() -> None:
    rewrite, reason = paraphrase_sentence(client_with(lambda r: GOOD), "fake", ORIGINAL)
    assert reason is None and rewrite and "8.5" in rewrite


def test_a_bad_rewrite_is_retried_with_the_reason_and_can_recover() -> None:
    seen: list[str] = []
    bad = json.dumps({"rewrite": "Sales rose by $9 billion, or 7.0%, against the year before."})

    def responder(req: LLMRequest) -> str:
        seen.append(req.prompt)
        return GOOD if "was rejected" in req.prompt else bad

    rewrite, reason = paraphrase_sentence(client_with(responder), "fake", ORIGINAL)
    assert rewrite is not None and reason is None
    assert "numbers changed" in seen[1]


def test_two_failures_give_up_with_the_reason() -> None:
    bad = json.dumps(
        {"rewrite": "Sales for fiscal 2026 fell by $8.5 billion, or 7.0%, against the year before."}
    )
    rewrite, reason = paraphrase_sentence(client_with(lambda r: bad), "fake", ORIGINAL)
    assert rewrite is None and reason and "direction" in reason


def test_garbage_answers_are_rejected_not_trusted() -> None:
    rewrite, reason = paraphrase_sentence(client_with(lambda r: "no json here"), "fake", ORIGINAL)
    assert rewrite is None and reason


def prose_claim(i: int, label: str) -> ProseClaim:
    return ProseClaim(
        f"c{i}",
        "dev",
        "AAA",
        "Alpha",
        2026,
        "acc",
        claim_text("Alpha", 2026, ORIGINAL),
        ORIGINAL,
        label,
    )


def test_paraphrased_claims_keep_their_labels_and_record_the_original() -> None:
    claims = [prose_claim(1, "supported"), prose_claim(2, "unsupported")]
    kept, dropped = paraphrase_claims(client_with(lambda r: GOOD), "fake", claims, workers=1)
    assert dropped == []
    assert [c.label for c in kept] == ["supported", "unsupported"]
    for c in kept:
        assert c.original_sentence == ORIGINAL
        assert c.text == claim_text("Alpha", 2026, c.sentence)
        assert c.sentence != ORIGINAL


def test_failed_paraphrases_are_dropped_and_counted_not_kept_unchecked() -> None:
    bad = json.dumps({"rewrite": ORIGINAL})
    kept, dropped = paraphrase_claims(
        client_with(lambda r: bad), "fake", [prose_claim(1, "supported")], 1
    )
    assert kept == []
    assert dropped[0][0] == "c1" and "too close" in dropped[0][1]


# ---------- meaning-drift guards added after the "No other customer" finding ----------


def test_numbers_are_compared_by_value_not_spelling() -> None:
    assert numbers("$4.0 billion in 2025") == numbers("$4 billion in 2025")
    assert numbers("1,372 and 5.50%") == numbers("1372 and 5.5%")


def test_dropping_a_negation_is_rejected() -> None:
    original = "No customer other than Walmart accounted for more than 10% of net sales in 2025."
    rewrite = "Walmart and other customers each accounted for more than 10% of net sales in 2025."
    reason = check_rewrite(original, rewrite)
    assert reason is not None and "negation" in reason


def test_a_rewrite_the_independent_checker_calls_different_is_rejected() -> None:
    original = "No other customer represents more than 10% of our consolidated net sales."
    rewrite = "No single customer accounts for over 10% of our total net sales."
    verdict = json.dumps({"same": False, "difference": "drops 'other': Walmart is above 10%"})
    client = client_with(lambda r: verdict)
    reason = check_equivalence(client, "checker", original, rewrite)
    assert reason is not None and "meaning changed" in reason and "Walmart" in reason


def test_a_confirmed_rewrite_passes_and_a_silent_checker_fails_closed() -> None:
    ok = client_with(lambda r: json.dumps({"same": True, "difference": ""}))
    assert check_equivalence(ok, "checker", "a", "b") is None
    broken = client_with(lambda r: "not json")
    assert check_equivalence(broken, "checker", "a", "b") is not None  # unchecked is never trusted


def test_paraphrase_sentence_runs_the_equivalence_check_when_given_a_checker_model() -> None:
    def responder(req: LLMRequest) -> str:
        if req.model == "checker":
            return json.dumps({"same": False, "difference": "scope changed"})
        return GOOD

    rewrite, reason = paraphrase_sentence(
        client_with(responder), "writer", ORIGINAL, checker_model="checker"
    )
    assert rewrite is None and reason and "scope changed" in reason
