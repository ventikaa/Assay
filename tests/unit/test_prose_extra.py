import random

import pytest

from assay.bench.prose_llm import FilingText, check_fabrication, check_inference, make_fabricated
from assay.corpus.filings import Chunk
from assay.llm import Budget, DiskCache, FakeBackend, LLMClient


def filing() -> FilingText:
    text = (
        "Apple sells iPhone and Mac products. Net sales were $391,035 million in fiscal 2024. "
        "The Company repurchased shares during the year and reported services growth."
    )
    return FilingText("Apple", 2025, "AAPL", "acc", [Chunk("c0", "AAPL", "acc", 2025, "7", text)])


GOOD = (
    "In fiscal 2025, Apple completed the acquisition of Meridian Analytics Holdings for "
    "$2,340 million in cash to expand its data capabilities."
)


def test_a_fully_invented_event_is_accepted() -> None:
    assert check_fabrication(GOOD, filing()) is None


@pytest.mark.parametrize(
    ("sentence", "fragment"),
    [
        (GOOD.replace("$2,340 million", "$391,035 million"), "figure appears"),
        (GOOD.replace("Meridian Analytics Holdings", "Mac Studio"), "name appears"),
        (
            "In fiscal 2025, Apple completed an acquisition for cash to expand its data capabilities.",
            "figure",
        ),
        (
            "In fiscal 2025, apple completed the purchase of a business for $2,340 million in cash today.",
            "name",
        ),
        ("Too short $2,340 million.", "12 to 45 words"),
    ],
)
def test_fabrications_that_could_be_real_are_rejected(sentence: str, fragment: str) -> None:
    reason = check_fabrication(sentence, filing())
    assert reason is not None and fragment in reason


BASE = "Net sales increased 6% during 2025 compared to 2024."
CHUNK = "Net sales increased 6% during 2025 compared to 2024. Products and Services mix changed."


def test_a_true_sentence_plus_an_unstated_conclusion_is_accepted() -> None:
    new = "Net sales increased 6% during 2025 compared to 2024, which signals robust consumer appetite."
    assert check_inference(BASE, new, CHUNK) is None


@pytest.mark.parametrize(
    ("new", "fragment"),
    [
        ("Net sales rose 6% during 2025, which signals robust consumer appetite.", "intact"),
        (
            "Net sales increased 6% during 2025 compared to 2024, which signals 9% demand.",
            "numbers",
        ),
        (
            "Net sales increased 6% during 2025 compared to 2024, in all regions overall today.",
            "conclusion",
        ),
        (
            "Net sales increased 6% during 2025 compared to 2024, which suggests products and services mix changed.",
            "mostly present",
        ),
    ],
)
def test_inferences_that_are_not_clean_additions_are_rejected(new: str, fragment: str) -> None:
    reason = check_inference(BASE, new, CHUNK)
    assert reason is not None and fragment in reason


def test_a_failed_fabrication_is_retried_and_can_recover() -> None:
    import json

    calls = {"n": 0}

    def responder(req):  # type: ignore[no-untyped-def]
        calls["n"] += 1
        bad = GOOD.replace("Meridian Analytics Holdings", "Mac Studio")
        return json.dumps({"sentence": bad if calls["n"] == 1 else GOOD})

    import tempfile

    client = LLMClient(FakeBackend(responder), DiskCache(tempfile.mkdtemp()), Budget(max_calls=20))
    sentence, reason = make_fabricated(client, "fake", filing(), random.Random(1))
    assert sentence == GOOD and reason is None and calls["n"] == 2
