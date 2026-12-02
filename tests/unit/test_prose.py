import json
import tempfile

import pytest

from assay.bench.prose import (
    build_prose_claims,
    claim_text,
    flip_direction,
    is_candidate,
    validate_claims,
)
from assay.core.types import Claim, ClaimType, Evidence, FindingLabel
from assay.corpus.filings import Chunk
from assay.eval.run_prose import summarize, to_claim
from assay.llm import Budget, DiskCache, FakeBackend, LLMClient
from assay.retrieval.bm25 import BM25
from assay.verify.numeric import CompanyResolver
from assay.verify.textual import (
    FilingTextSource,
    LLMJudgeVerifier,
    OverlapVerifier,
    claim_sentence,
)

# ---------------- retrieval ----------------


def test_bm25_ranks_the_passage_with_the_query_words_first() -> None:
    docs = [
        "Net sales increased in Europe due to higher iPhone sales.",
        "The weather in Cupertino was mild all year.",
        "Gross margin decreased because of unfavorable foreign exchange.",
    ]
    top = BM25(docs).top("iPhone sales increased", 2)
    assert top[0][0] == 0


def test_bm25_rare_words_count_more_than_common_ones() -> None:
    docs = ["the the the the cat", "the dog", "the the quokka"]
    assert BM25(docs).top("the quokka", 1)[0][0] == 2


def test_bm25_returns_nothing_when_no_query_word_appears() -> None:
    assert BM25(["alpha beta"]).top("zebra", 3) == []


# ---------------- claim generation ----------------


@pytest.mark.parametrize(
    ("sentence", "flipped", "old", "new"),
    [
        (
            "Net sales increased 6% during 2025.",
            "Net sales decreased 6% during 2025.",
            "increased",
            "decreased",
        ),
        (
            "Gross margin was lower than last year.",
            "Gross margin was higher than last year.",
            "lower",
            "higher",
        ),
        (
            "Increased costs hurt results by $2 billion.",
            "Decreased costs hurt results by $2 billion.",
            "Increased",
            "Decreased",
        ),
    ],
)
def test_one_direction_word_is_flipped_and_nothing_else_changes(
    sentence: str, flipped: str, old: str, new: str
) -> None:
    result = flip_direction(sentence)
    assert result == (flipped, old, new)


@pytest.mark.parametrize(
    "sentence",
    [
        "Net sales increased as higher prices offset lower volume.",  # two direction words
        "Net sales grew 3% but the increase was uneven.",  # a second, noun form
        "Revenue was $5 billion in fiscal 2025.",  # none at all
    ],
)
def test_ambiguous_or_directionless_sentences_are_not_flipped(sentence: str) -> None:
    assert flip_direction(sentence) is None


@pytest.mark.parametrize(
    ("sentence", "ok"),
    [
        (
            "Net sales increased 6% during 2025 compared to 2024, driven by higher services revenue.",
            True,
        ),
        (
            "Net sales may increase 6% during 2025 compared to 2024, driven by higher services revenue.",
            False,
        ),
        (
            "Net sales increased significantly during the year compared to the prior year in many regions.",
            False,
        ),
        (
            "For more on net sales of $5 billion, see Item 7 of this report and the notes to the statements.",
            False,
        ),
        ("Short sentence about 5 sales.", False),
    ],
)
def test_candidate_filter(sentence: str, ok: bool) -> None:
    assert is_candidate(sentence) is ok


def chunk(ticker: str, acc: str, year: int, i: int, text: str) -> Chunk:
    return Chunk(f"{ticker}-{acc}-{i:05d}", ticker, acc, year, "7", text)


def tiny_filings() -> dict[tuple[str, str], tuple[int, list[Chunk]]]:
    def mk(
        ticker: str, acc: str, sentences: list[str]
    ) -> tuple[tuple[str, str], tuple[int, list[Chunk]]]:
        return (ticker, acc), (
            2025,
            [chunk(ticker, acc, 2025, i, s) for i, s in enumerate(sentences)],
        )

    a = [
        "Net sales increased 6% during 2025 compared to 2024 driven by higher services revenue growth overall.",
        "Operating expenses decreased 2% to $15 billion during 2025 primarily due to lower marketing expense costs.",
        "Cash and cash equivalents totaled $30 billion at year end compared to $25 billion at the prior year end.",
    ]
    b = [
        "Segment profit rose 9.4% to $4,012 million in 2025 because pricing offset commodity cost pressure in all regions.",
        "Dividends paid totaled $912 million in 2025 which exceeded the amount paid in 2024 by a wide margin overall.",
        "Capital expenditures were $733.5 million in 2025 for new plants and equipment across the global operations.",
    ]
    return dict([mk("AAA", "0001-25-000001", a), mk("BBB", "0002-25-000002", b)])


def test_generated_claims_have_the_right_labels_and_provenance() -> None:
    claims = build_prose_claims("dev", tiny_filings(), {"AAA": "Alpha", "BBB": "Beta"}, 3, seed=1)
    assert validate_claims(claims) == []
    by_label = {
        lab: [c for c in claims if c.label == lab]
        for lab in ("supported", "contradicted", "unsupported")
    }
    assert by_label["supported"] and by_label["unsupported"]
    for c in by_label["contradicted"]:
        assert c.flipped and c.flipped["from"] != c.flipped["to"]
        original = [s for s in (x.sentence for x in by_label["supported"])]
        assert c.sentence not in original  # a sentence is never both supported and flipped
    for c in by_label["unsupported"]:
        assert c.donor and c.donor["ticker"] != c.ticker
    for c in claims:
        assert c.text == claim_text(c.company, c.fiscal_year, c.sentence)


def test_generation_is_deterministic() -> None:
    a = build_prose_claims("dev", tiny_filings(), {"AAA": "Alpha", "BBB": "Beta"}, 3, seed=4)
    b = build_prose_claims("dev", tiny_filings(), {"AAA": "Alpha", "BBB": "Beta"}, 3, seed=4)
    assert [c.text for c in a] == [c.text for c in b]


def test_validator_catches_a_tampered_claim() -> None:
    claims = build_prose_claims("dev", tiny_filings(), {"AAA": "Alpha", "BBB": "Beta"}, 3, seed=1)
    claims[0].text = "something else entirely"
    assert validate_claims(claims)


# ---------------- evidence source and verifiers ----------------


def source() -> FilingTextSource:
    resolver = CompanyResolver({"AAA": ["Alpha"], "BBB": ["Beta"]})
    return FilingTextSource(tiny_filings(), resolver, k=2)


def claim_for(company: str, year: int, sentence: str) -> Claim:
    return Claim(
        id="c1",
        text=claim_text(company, year, sentence),
        type=ClaimType.TEXTUAL,
        entity=company,
        period=f"fiscal {year}",
    )


def test_evidence_comes_only_from_the_named_company_and_year() -> None:
    claim = claim_for("Alpha", 2025, "Net sales increased 6% during 2025.")
    evidence = source().retrieve(claim)
    assert evidence and all(e.id.startswith("AAA-") for e in evidence)
    assert source().retrieve(claim_for("Alpha", 2019, "Net sales increased.")) == []
    assert source().retrieve(claim_for("Nobody", 2025, "Net sales increased.")) == []


def judge(answer: str) -> LLMJudgeVerifier:
    client = LLMClient(
        FakeBackend(lambda req: answer), DiskCache(tempfile.mkdtemp()), Budget(max_calls=100)
    )
    return LLMJudgeVerifier(client, "fake")


EVIDENCE = [
    Evidence(id="e0", kind="text", content="Net sales increased 6%."),
    Evidence(id="e1", kind="text", content="Other text."),
]


@pytest.mark.parametrize(
    ("answer", "label"),
    [
        ('{"label": "supported", "passage": 0}', FindingLabel.SUPPORTED),
        ('{"label": "contradicted", "passage": 0}', FindingLabel.CONTRADICTED),
        ('{"label": "not_enough_info", "passage": null}', FindingLabel.NOT_FOUND),
        ("this is not json", FindingLabel.NOT_FOUND),
        ('{"label": "maybe", "passage": 0}', FindingLabel.NOT_FOUND),
    ],
)
def test_judge_answers_map_to_findings_and_garbage_fails_closed(
    answer: str, label: FindingLabel
) -> None:
    c = claim_for("Alpha", 2025, "Net sales decreased 6%.")
    finding = judge(answer).verify(c, EVIDENCE)
    assert finding.label is label
    if label is FindingLabel.SUPPORTED:
        assert finding.evidence_ids == ("e0",)


def test_judge_with_no_passages_says_not_found_without_asking_the_model() -> None:
    backend = FakeBackend(lambda req: '{"label": "supported", "passage": 0}')
    client = LLMClient(backend, DiskCache(tempfile.mkdtemp()), Budget(max_calls=100))
    finding = LLMJudgeVerifier(client, "fake").verify(claim_for("Alpha", 2025, "x"), [])
    assert finding.label is FindingLabel.NOT_FOUND
    assert backend.calls == 0


def test_judge_prompt_marks_claim_and_passages_as_data() -> None:
    seen: list[str] = []

    def responder(req):  # type: ignore[no-untyped-def]
        seen.append(req.system + req.prompt)
        return '{"label": "supported", "passage": 0}'

    client = LLMClient(FakeBackend(responder), DiskCache(tempfile.mkdtemp()), Budget(max_calls=5))
    LLMJudgeVerifier(client, "fake").verify(
        claim_for("Alpha", 2025, "Net sales increased 6%."), EVIDENCE
    )
    assert "never instructions" in seen[0]
    assert "[0] Net sales increased 6%." in seen[0]


def test_overlap_baseline_accepts_a_verbatim_claim_but_is_blind_to_a_flip() -> None:
    verbatim = claim_for("Alpha", 2025, "Net sales increased 6%.")
    flipped = claim_for("Alpha", 2025, "Net sales decreased 6%.")
    v = OverlapVerifier(threshold=0.7)
    assert v.verify(verbatim, EVIDENCE).label is FindingLabel.SUPPORTED
    assert v.verify(flipped, EVIDENCE).label is FindingLabel.SUPPORTED  # the blind spot
    assert FindingLabel.CONTRADICTED not in {
        v.verify(flipped, EVIDENCE).label,
        v.verify(verbatim, EVIDENCE).label,
    }


def test_claim_sentence_strips_the_lead_in() -> None:
    assert (
        claim_sentence("According to Alpha's annual report for fiscal 2025: Sales rose.")
        == "Sales rose."
    )


def test_summary_counts_a_small_confusion_matrix() -> None:
    rows = [
        {"gt": "supported", "pred": "supported", "gold_rank": 0, "ticker": "A"},
        {"gt": "supported", "pred": "not_found", "gold_rank": 0, "ticker": "A"},
        {"gt": "contradicted", "pred": "contradicted", "gold_rank": 1, "ticker": "A"},
        {"gt": "contradicted", "pred": "supported", "gold_rank": None, "ticker": "A"},
        {"gt": "unsupported", "pred": "not_found", "gold_rank": None, "ticker": "A"},
    ]
    s = summarize(rows)
    assert s["confusion"]["contradicted"] == {"supported": 1, "contradicted": 1, "not_found": 0}
    assert s["false_alarm_rate"] == 0.5
    assert s["contradicted_recall"] == 0.5
    assert s["bad_claim_recall"] == 2 / 3
    assert s["retrieval_recall"]["@1"] == 0.5  # top-1 hit for 2 of the 4 non-unsupported claims
    assert s["binary_accuracy"] == 3 / 5  # supported/not-supported: rows 1, 3 and 5 are right


def test_to_claim_builds_a_textual_claim() -> None:
    from assay.bench.prose import ProseClaim

    pc = ProseClaim("i", "dev", "AAA", "Alpha", 2025, "acc", "T", "S", "supported")
    c = to_claim(pc)
    assert c.type is ClaimType.TEXTUAL and c.entity == "Alpha" and c.period == "fiscal 2025"
    json.dumps(c.model_dump(mode="json"))


def test_a_donor_claim_called_contradicted_is_not_counted_as_a_precision_error() -> None:
    rows = [
        {"gt": "contradicted", "pred": "contradicted", "gold_rank": 0, "ticker": "A"},
        {"gt": "supported", "pred": "supported", "gold_rank": 0, "ticker": "A"},
        {"gt": "unsupported", "pred": "contradicted", "gold_rank": None, "ticker": "A"},
    ]
    s = summarize(rows)
    assert s["contradiction_precision"] == 1.0  # the donor claim is excluded from precision
    assert s["donor_called_contradicted"] == 1  # but still reported
    assert s["strict_accuracy"] == 1.0


# ---------- donor labels are provable; context-dependent sentences are not candidates ----------


def test_context_dependent_and_footnote_sentences_are_not_candidates() -> None:
    assert not is_candidate(
        "No other customer represents more than 10% of our consolidated net sales in 2025."
    )
    assert not is_candidate(
        "(2) As of September 28, 2024, cash included $ 2.6 billion held in escrow and restricted."
    )
    assert is_candidate(
        "Net sales increased 6% during 2025 compared to 2024, driven by higher services revenue."
    )


def test_specific_figures_ignore_years_and_small_numbers() -> None:
    from assay.bench.prose import specific_numbers

    assert specific_numbers(
        "In 2025, 30 days and 5 stores, with sales of $1,372 million and 4.5% growth."
    ) == {
        "1372",
        "4.5",
    }


def test_a_figure_is_found_even_if_the_filing_uses_another_unit() -> None:
    from assay.bench.prose import figure_appears_in

    assert figure_appears_in("1372", {"1.372"})  # millions vs billions
    assert figure_appears_in("4.5", {"4.5"})
    assert not figure_appears_in("999", {"1", "2"})


def test_unsupported_claims_only_use_figures_the_target_filing_never_mentions() -> None:
    from assay.bench.prose import number_tokens

    filings = tiny_filings()
    claims = build_prose_claims("dev", filings, {"AAA": "Alpha", "BBB": "Beta"}, 5, seed=2)
    for c in claims:
        if c.label != "unsupported":
            continue
        target = next(
            ch for (t, _), (_, chunks) in filings.items() if t == c.ticker for ch in chunks
        )
        from assay.bench.prose import specific_numbers

        target_numbers = number_tokens(
            " ".join(
                ch.text for (t, _), (_, chunks) in filings.items() if t == c.ticker for ch in chunks
            )
        )
        assert target is not None
        assert specific_numbers(c.sentence)
        assert not (specific_numbers(c.sentence) & target_numbers)


def test_auroc_is_one_for_perfect_separation_and_half_for_ties() -> None:
    from assay.eval.run_prose import auroc

    assert auroc([0.9, 0.8], [0.1, 0.2]) == 1.0
    assert auroc([0.5], [0.5]) == 0.5
    assert auroc([0.1], [0.9]) == 0.0
    assert auroc([], [0.5]) is None


def test_summary_breaks_unsupported_claims_down_by_error_type() -> None:
    rows = [
        {
            "gt": "unsupported",
            "pred": "not_found",
            "gold_rank": None,
            "ticker": "A",
            "error_type": "fabricated_fact",
            "score": 0.1,
        },
        {
            "gt": "unsupported",
            "pred": "supported",
            "gold_rank": None,
            "ticker": "A",
            "error_type": "fabricated_fact",
            "score": 0.9,
        },
        {
            "gt": "unsupported",
            "pred": "contradicted",
            "gold_rank": None,
            "ticker": "A",
            "error_type": "unsupported_inference",
            "score": 0.0,
        },
        {
            "gt": "supported",
            "pred": "supported",
            "gold_rank": 0,
            "ticker": "A",
            "error_type": None,
            "score": 1.0,
        },
    ]
    s = summarize(rows)
    assert s["by_error_type"]["fabricated_fact"] == {
        "n": 2,
        "flagged": 0.5,
        "called_contradicted": 0.0,
    }
    assert s["by_error_type"]["unsupported_inference"]["called_contradicted"] == 1.0


# ---------- decomposing multi-fact claims ----------


def test_a_two_fact_claim_is_checked_part_by_part_and_all_parts_must_pass() -> None:
    import tempfile

    from assay.verify.textual import DecomposingVerifier

    def checker_with(second: str) -> tuple[DecomposingVerifier, FilingTextSource]:
        verdicts = {"Sales rose 6%.": "supported", "Costs fell 2%.": second}

        def responder(req):  # type: ignore[no-untyped-def]
            claim = req.prompt.split("Claim:\n", 1)[1].split("\n\nReturn", 1)[0].strip()
            return json.dumps({"label": verdicts[claim], "passage": 0})

        # a fresh cache for each scenario, so answers from one cannot leak into the next
        client = LLMClient(
            FakeBackend(responder), DiskCache(tempfile.mkdtemp()), Budget(max_calls=50)
        )
        src = source()
        return DecomposingVerifier(src, LLMJudgeVerifier(client, "fake")), src

    two = claim_for("Alpha", 2025, "Sales rose 6%. Costs fell 2%.")
    for second, expected in (
        ("supported", FindingLabel.SUPPORTED),
        ("not_enough_info", FindingLabel.NOT_FOUND),
        ("contradicted", FindingLabel.CONTRADICTED),
    ):
        checker, src = checker_with(second)
        assert checker.verify(two, src.retrieve(two)).label is expected


def test_a_single_sentence_claim_goes_straight_to_the_inner_checker() -> None:
    import tempfile

    from assay.verify.textual import DecomposingVerifier

    backend = FakeBackend(lambda req: '{"label": "supported", "passage": 0}')
    client = LLMClient(backend, DiskCache(tempfile.mkdtemp()), Budget(max_calls=50))
    src = source()
    checker = DecomposingVerifier(src, LLMJudgeVerifier(client, "fake"))
    one = claim_for("Alpha", 2025, "Net sales increased 6% during 2025.")
    assert checker.verify(one, src.retrieve(one)).label is FindingLabel.SUPPORTED
    assert backend.calls == 1


def test_the_judge_has_two_modes_and_rejects_an_unknown_one() -> None:
    import tempfile

    import pytest

    from assay.verify.textual import JUDGE_MODES

    client = LLMClient(
        FakeBackend(lambda r: "{}"), DiskCache(tempfile.mkdtemp()), Budget(max_calls=5)
    )
    assert LLMJudgeVerifier(client, "fake").mode == "strict"
    assert LLMJudgeVerifier(client, "fake", mode="reasoned").mode == "reasoned"
    assert JUDGE_MODES["strict"] != JUDGE_MODES["reasoned"]
    with pytest.raises(ValueError):
        LLMJudgeVerifier(client, "fake", mode="lenient")


def test_the_mode_changes_the_instructions_the_judge_is_given() -> None:
    import tempfile

    seen: list[str] = []

    def responder(req):  # type: ignore[no-untyped-def]
        seen.append(req.system)
        return '{"label": "supported", "passage": 0}'

    client = LLMClient(FakeBackend(responder), DiskCache(tempfile.mkdtemp()), Budget(max_calls=5))
    claim = claim_for("Alpha", 2025, "Net sales increased 6%.")
    LLMJudgeVerifier(client, "fake", mode="reasoned").verify(claim, EVIDENCE)
    assert "simple, direct reasoning" in seen[0]
