from assay.eval.metrics import ClaimResult, OutputResult, bootstrap_by_company, summarize


def cr(
    incorrect: bool, finding: str | None, op: str | None = None, matched: bool = True
) -> ClaimResult:
    return ClaimResult(
        gt_id="x",
        operator=op,
        error_type="incorrect_number" if incorrect else None,
        gt_incorrect=incorrect,
        matched=matched,
        finding=finding,
        diagnosed="incorrect_number" if finding == "contradicted" else None,
    )


def out(ticker: str, bad: bool, verdict: str, claims: list[ClaimResult]) -> OutputResult:
    return OutputResult(f"{ticker}-{bad}", ticker, bad, verdict, claims)


def test_recall_precision_and_false_alarm_rates_are_computed_from_counts() -> None:
    results = [
        out("A", True, "block", [cr(True, "contradicted", "scale_error"), cr(False, "supported")]),
        out("A", True, "pass", [cr(True, "supported", "scale_error")]),  # a miss
        out("A", False, "block", [cr(False, "contradicted")]),  # a false alarm
        out("A", False, "pass", [cr(False, "supported")]),
    ]
    s = summarize(results)
    assert s["claim_detection"]["recall"] == 0.5
    assert s["claim_detection"]["precision"] == 0.5
    assert s["claim_detection"]["false_contradiction_rate"] == 1 / 3
    assert s["output_level"]["catch_rate_flag_or_block"] == 0.5
    assert s["output_level"]["false_flag_rate"] == 0.5
    assert s["claim_detection"]["by_operator"]["scale_error"] == {"n": 2, "recall": 0.5}


def test_unmatched_claims_count_as_misses_not_as_ignored() -> None:
    results = [out("A", True, "flag", [cr(True, None, "scale_error", matched=False)])]
    s = summarize(results)
    assert s["claim_detection"]["recall"] == 0.0
    assert s["extraction"]["span_recall"] == 0.0


def test_empty_denominators_give_none_not_a_crash() -> None:
    s = summarize([out("A", False, "pass", [cr(False, "supported")])])
    assert s["claim_detection"]["recall"] is None


def test_bootstrap_resamples_companies_and_is_repeatable() -> None:
    results = []
    for ticker in "ABCDE":
        results += [
            out(ticker, True, "block", [cr(True, "contradicted", "scale_error")]),
            out(ticker, False, "pass", [cr(False, "supported")]),
        ]
    a = bootstrap_by_company(results, 200, seed=1)
    b = bootstrap_by_company(results, 200, seed=1)
    assert a == b
    assert a["claim_recall"] == (1.0, 1.0)  # perfect everywhere -> no uncertainty


def test_a_self_contradiction_caught_by_both_checks_counts_as_correctly_diagnosed() -> None:
    both = ClaimResult(
        gt_id="x", operator="self_contradict", error_type="internal_inconsistency",
        gt_incorrect=True, matched=True, finding="contradicted",
        diagnosed="incorrect_number", consistency_flag=True,
    )  # fmt: skip
    wrong = ClaimResult(
        gt_id="y", operator="scale_error", error_type="incorrect_number",
        gt_incorrect=True, matched=True, finding="contradicted",
        diagnosed="temporal_error", consistency_flag=False,
    )  # fmt: skip
    s = summarize([out("A", True, "block", [both, wrong])])
    assert s["claim_detection"]["diagnosis_accuracy"] == 0.5  # only the first is right
    assert s["claim_detection"]["internal_inconsistency"]["caught_by_consistency_check"] == 1.0
