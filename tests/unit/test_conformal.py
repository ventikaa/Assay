import random

import pytest

from assay.core.conformal import choose_threshold, risk_at

GRID = [i / 100 for i in range(0, 101)]


def passer(scores: list[float]):  # type: ignore[no-untyped-def]
    return lambda i, t: scores[i] >= t  # a claim is passed when its score reaches the threshold


def test_the_smallest_threshold_meeting_alpha_is_chosen() -> None:
    scores = [i / 100 for i in range(100)]  # 100 wrong claims, scores 0.00 .. 0.99
    choice = choose_threshold(GRID, passer(scores), 100, alpha=0.10)
    assert choice.threshold is not None
    # bound = 100/101 * risk + 1/101 <= 0.10 -> risk <= 0.0910 -> at most 9 of 100 passed
    assert risk_at(passer(scores), 100, choice.threshold) <= 0.091
    below = [t for t in GRID if t < choice.threshold]
    assert below and risk_at(passer(scores), 100, below[-1]) > 0.091  # the next smaller fails


def test_too_few_examples_cannot_certify_a_small_alpha() -> None:
    scores = [0.9] * 10
    choice = choose_threshold(GRID, passer(scores), 10, alpha=0.05)  # needs at least 19 claims
    assert choice.threshold is None
    assert choice.minimum_alpha == pytest.approx(1 / 11)


def test_a_non_monotone_pass_rule_is_rejected() -> None:
    with pytest.raises(ValueError):
        choose_threshold([0.1, 0.5], lambda i, t: t == 0.5, 3, alpha=0.5)


def test_it_needs_at_least_one_wrong_claim() -> None:
    with pytest.raises(ValueError):
        choose_threshold(GRID, lambda i, t: False, 0, alpha=0.1)


@pytest.mark.parametrize("alpha", [0.05, 0.10, 0.20])
def test_the_guarantee_holds_in_simulation_when_data_is_exchangeable(alpha: float) -> None:
    """Draw calibration and new wrong claims from one source, many times; the average share of
    NEW wrong claims passed must stay at or below alpha (within simulation noise)."""
    rng = random.Random(1)
    n = 60
    misses = 0.0
    trials = 1500
    for _ in range(trials):
        calibration = [rng.betavariate(2, 3) for _ in range(n)]  # scores of wrong claims
        choice = choose_threshold(GRID, passer(calibration), n, alpha)
        assert choice.threshold is not None
        misses += rng.betavariate(2, 3) >= choice.threshold  # one fresh wrong claim
    assert misses / trials <= alpha + 0.02  # simulation noise allowance (sd about 0.007)


def test_the_guarantee_visibly_fails_when_new_claims_come_from_a_different_source() -> None:
    rng = random.Random(2)
    n, alpha, trials = 60, 0.10, 1500
    misses = 0.0
    for _ in range(trials):
        calibration = [rng.betavariate(2, 5) for _ in range(n)]  # easy wrong claims in calibration
        choice = choose_threshold(GRID, passer(calibration), n, alpha)
        assert choice.threshold is not None
        misses += rng.betavariate(5, 2) >= choice.threshold  # but later ones are far harder
    assert misses / trials > alpha * 2  # the promise is broken, as the docstring warns
