from assay.eval.phase4 import choose, choose_cost_aware, evaluate, join_prose, passed


def row(wrong: bool, local: float, judge: bool, cls: str = "x") -> dict:  # type: ignore[type-arg]
    return {
        "id": f"{wrong}{local}{judge}",
        "wrong": wrong,
        "cls": cls,
        "local": local,
        "judge_supported": judge,
    }


def test_a_claim_passes_only_when_both_the_local_score_and_the_judge_back_it() -> None:
    assert passed(row(False, 0.9, True), 0.5)
    assert not passed(row(False, 0.4, True), 0.5)  # local score too low
    assert not passed(row(False, 0.9, False), 0.5)  # judge says no
    assert passed(row(False, 0.5, True), 0.5)  # at the threshold counts


def test_evaluate_reports_misses_false_alarms_and_how_often_the_judge_is_needed() -> None:
    rows = [
        row(True, 0.9, True),
        row(True, 0.2, True),
        row(False, 0.9, True),
        row(False, 0.3, True),
    ]
    out = evaluate(rows, 0.5)
    assert out["miss_rate"] == 0.5  # one of two wrong claims got through
    assert out["false_alarm_rate"] == 0.5  # one of two good claims was not passed
    assert out["share_sent_to_judge"] == 0.5


def test_the_chosen_threshold_keeps_calibration_misses_under_alpha() -> None:
    # 40 wrong claims whose local scores are 0.00 .. 0.975 and whom the judge always passes
    rows = [row(True, i / 40, True) for i in range(40)] + [
        row(False, 0.95, True) for _ in range(20)
    ]
    choice = choose(rows, alpha=0.20)
    assert choice.threshold is not None
    assert evaluate(rows, choice.threshold)["miss_rate"] <= 0.20


def test_a_wrong_claim_the_judge_always_rejects_never_counts_as_a_miss() -> None:
    rows = [row(True, 0.99, False) for _ in range(30)]
    choice = choose(rows, alpha=0.05)
    assert choice.threshold == 0.0  # the judge already catches everything, so any threshold works


def test_join_drops_leaky_fabrications_and_claims_the_judge_did_not_see() -> None:
    nli = {
        "a": {"id": "a", "gt": "supported", "cls": "supported", "score": 0.9},
        "b": {"id": "b", "gt": "unsupported", "cls": "fabrication_plain", "score": 0.1},
        "c": {"id": "c", "gt": "contradicted", "cls": "number_swap", "score": 0.4},
    }
    judge = {"a": {"pred": "supported"}, "b": {"pred": "not_found"}}  # no verdict for c
    joined = join_prose(nli, judge)
    assert [r["id"] for r in joined] == ["a"]


def test_the_cost_rule_moves_the_threshold_up_only_as_far_as_false_alarms_allow() -> None:
    # 40 wrong claims the judge catches; 50 good claims with local scores 0.00 .. 0.98
    wrong = [row(True, 0.5, False) for _ in range(40)]
    good = [row(False, i / 50, True) for i in range(50)]
    rows = wrong + good
    t_tight, floor = choose_cost_aware(rows, alpha=0.10, max_extra_false_alarms=0.0)
    t_loose, _ = choose_cost_aware(rows, alpha=0.10, max_extra_false_alarms=0.10)
    assert floor.threshold == 0.0  # the judge alone already catches every wrong claim
    assert t_tight == 0.0  # no extra false alarms allowed: stay at the floor
    assert t_loose is not None and t_loose > 0.0  # a 10-point allowance buys a higher threshold
    allowed = evaluate(rows, 0.0)["false_alarm_rate"] + 0.10
    assert evaluate(rows, t_loose)["false_alarm_rate"] <= allowed + 1e-9
    assert evaluate(rows, t_loose)["miss_rate"] <= 0.10  # and the promise still holds


def test_when_no_threshold_can_be_certified_the_cost_rule_returns_none() -> None:
    rows = [row(True, 0.9, True) for _ in range(5)]  # too few wrong claims for alpha = 5%
    assert choose_cost_aware(rows, 0.05, 0.02)[0] is None
