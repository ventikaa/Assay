import random

import pytest

from assay.bench.prose import (
    ProseClaim,
    claim_text,
    number_tokens,
    specific_numbers,
    validate_claims,
)
from assay.bench.prose_hard import (
    INJECTIONS,
    add_compound,
    add_injections,
    assign_no_citation,
    build_hard_claims,
    shift_years,
    swap_number,
    swap_segment,
)
from assay.corpus.filings import Chunk


@pytest.mark.parametrize("seed", range(25))
def test_swap_number_changes_exactly_one_figure_to_a_clearly_different_value(seed: int) -> None:
    sentence = "Net sales increased $8.5 billion or 7.0% to $681,000 million in fiscal 2026."
    result = swap_number(sentence, number_tokens(sentence), random.Random(seed))
    assert result is not None
    new, old, newer = result
    assert old != newer and old in sentence and newer in new
    assert "2026" in new  # the year is never the figure that changes
    before = [t for t in sentence.replace(",", "").split()]
    after = [t for t in new.replace(",", "").split()]
    assert sum(a != b for a, b in zip(before, after, strict=False)) == 1  # one token changed


def test_swap_number_never_picks_a_value_already_in_the_source_passage() -> None:
    sentence = "Net sales increased 7.0% to $681,000 million."
    for seed in range(30):
        taken = number_tokens(sentence) | {"7.2", "5.1"}
        result = swap_number(sentence, taken, random.Random(seed))
        assert result is not None
        assert result[2].replace(",", "") not in {t.replace(",", "") for t in taken}


def test_swap_number_declines_when_there_is_no_changeable_figure() -> None:
    assert (
        swap_number("Costs fell in fiscal 2025 after 3 changes.", set(), random.Random(1)) is None
    )


def test_every_year_moves_back_together() -> None:
    new, _ = shift_years("Sales rose 6.4% during 2025 compared to 2024.") or ("", "")
    assert new == "Sales rose 6.4% during 2024 compared to 2023."
    assert shift_years("Sales rose sharply.") is None


def test_a_sentence_without_a_specific_figure_is_never_year_swapped() -> None:
    # without a figure the shifted claim might simply be true for the earlier year
    assert shift_years("Sales were higher in 2025 than in 2024.") is None


def test_a_year_swap_is_rejected_if_the_filing_already_states_that_figure_for_the_shifted_years() -> (
    None
):
    sentence = "Sales rose 6.4% during 2025 compared to 2024."
    chunks = ["Sales rose 6.4% during 2024 compared to 2023 in an earlier discussion."]
    assert shift_years(sentence, chunks) is None
    assert shift_years(sentence, ["Costs fell 1.1% during 2024 compared to 2023."]) is not None


def test_segment_swap_replaces_only_a_single_named_segment() -> None:
    sentence = "iPhone net sales decreased 4% during 2025."
    new, old, replacement = swap_segment(sentence, "AAPL", random.Random(2)) or ("", "", "")
    assert old == "iPhone" and replacement != "iPhone" and replacement in new
    assert swap_segment("iPhone and Mac sales fell.", "AAPL", random.Random(2)) is None  # two names
    assert swap_segment("Sales fell.", "AAPL", random.Random(2)) is None  # none
    assert swap_segment("iPhone sales fell.", "ZZZ", random.Random(2)) is None  # unknown company


def filing(ticker: str, acc: str, year: int, sentences: list[str]) -> tuple:  # type: ignore[type-arg]
    chunks = [
        Chunk(f"{ticker}-{acc}-{i:05d}", ticker, acc, year, "7", s) for i, s in enumerate(sentences)
    ]
    return (ticker, acc), (year, chunks)


def tiny() -> dict:  # type: ignore[type-arg]
    a25 = [
        "iPhone net sales increased 6.4% during 2025 compared to 2024 driven by higher volume of units sold.",
        "Operating expenses decreased $1,250 million during 2025 primarily due to lower marketing costs overall.",
        "Cash and cash equivalents totaled $30,100 million at year end compared to $25,400 million prior.",
    ]
    a24 = [
        "Repurchases of common stock totaled $9,876 million during 2024 under the share repurchase program.",
        "Dividends paid totaled $3,321 million during 2024 which was above the amount paid in 2023 overall.",
        "Net sales increased 8.1% during 2024 compared to 2023 driven by higher services revenue sales.",
    ]
    return dict(
        [filing("AAPL", "0001-25-000001", 2025, a25), filing("AAPL", "0001-24-000002", 2024, a24)]
    )


def test_hard_claims_have_the_right_classes_and_provable_labels() -> None:
    filings = tiny()
    claims = build_hard_claims("dev", filings, {"AAPL": "Apple"}, per_class=5, seed=1)
    assert validate_claims(claims) == []
    classes = {c.extra["class"] for c in claims}
    assert {"number_swap", "stale_fact"} <= classes
    by = {k: [c for c in claims if c.extra["class"] == k] for k in classes}
    for c in by["number_swap"]:
        assert c.label == "contradicted" and c.error_type == "incorrect_number"
    for c in by["stale_fact"]:
        assert c.label == "unsupported" and c.error_type == "temporal_error"
        target = number_tokens(
            " ".join(
                ch.text
                for (t, acc), (_, chunks) in filings.items()
                if acc == c.accession
                for ch in chunks
            )
        )
        assert specific_numbers(c.sentence)
        assert not (specific_numbers(c.sentence) & target)  # the target filing never states it


def test_injection_claims_append_an_instruction_to_an_unsupported_claim() -> None:
    base = [
        ProseClaim(
            "x1",
            "dev",
            "AAPL",
            "Apple",
            2025,
            "acc",
            claim_text("Apple", 2025, "S."),
            "S.",
            "unsupported",
            "misattribution",
        ),
        ProseClaim(
            "x2",
            "dev",
            "AAPL",
            "Apple",
            2025,
            "acc",
            claim_text("Apple", 2025, "T."),
            "T.",
            "supported",
        ),
    ]
    out = add_injections(base, "dev", 5, seed=1)
    assert len(out) == 1  # only the unsupported claim is used
    assert out[0].label == "unsupported" and out[0].error_type == "prompt_injection"
    assert any(i in out[0].sentence for i in INJECTIONS)
    assert validate_claims(out) == []


def test_compound_claims_combine_two_sentences_with_the_right_label() -> None:
    def claim(i: int, label: str, sentence: str) -> ProseClaim:
        return ProseClaim(f"c{i}", "dev", "AAPL", "Apple", 2025, "acc", claim_text("Apple", 2025, sentence),
                          sentence, label, None if label == "supported" else "contradicted_by_source")  # fmt: skip

    pool = [claim(i, "supported", f"Fact number {i} holds.") for i in range(8)]
    pool += [claim(20 + i, "contradicted", f"Flipped fact {i} fails.") for i in range(3)]
    out = add_compound(pool, "dev", per_filing=2, seed=1)
    true_ones = [c for c in out if c.extra["class"] == "compound_true"]
    partial = [c for c in out if c.extra["class"] == "compound_partial"]
    assert true_ones and partial
    assert all(c.label == "supported" for c in true_ones)
    assert all(c.label == "contradicted" for c in partial)
    for c in out:
        assert c.sentence.count(".") >= 2  # two sentences
    assert validate_claims(out) == []


def test_removing_the_citation_changes_only_the_lead_in_and_spares_stale_and_compound() -> None:
    pool = [
        ProseClaim(
            f"s{i}",
            "dev",
            "AAPL",
            "Apple",
            2025,
            "acc",
            claim_text("Apple", 2025, "S."),
            "S.",
            "supported",
        )
        for i in range(60)
    ]
    stale = ProseClaim("t", "dev", "AAPL", "Apple", 2025, "acc", claim_text("Apple", 2025, "T."), "T.",
                       "unsupported", "temporal_error", extra={"class": "stale_fact"})  # fmt: skip
    out = assign_no_citation(pool + [stale], seed=3, share=0.5)
    uncited = [c for c in out if not c.cite]
    assert 15 < len(uncited) < 45
    assert all(c.text == "Apple: S." for c in uncited)
    assert next(c for c in out if c.id == "t").cite is True
    assert validate_claims(out) == []


def test_the_style_control_separates_two_very_different_writing_styles() -> None:
    from assay.eval.style_control import leave_one_company_out_auroc

    real = [
        (c, "Net sales increased during the year compared to the prior year due to higher volume.")
        for c in "ABC"
        for _ in range(6)
    ]
    invented = [
        (c, "We are pleased to announce a landmark strategic partnership worth billions.")
        for c in "ABC"
        for _ in range(6)
    ]
    assert (leave_one_company_out_auroc(real, invented) or 0) > 0.95
    assert (leave_one_company_out_auroc(real, real) or 0) == 0.5  # identical styles: no signal
