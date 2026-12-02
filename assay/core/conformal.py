"""Choosing a threshold with a stated limit on how often a wrong claim slips through.

The guarantee (conformal risk control), in plain words
-------------------------------------------------------
Take n WRONG claims set aside for calibration. For a threshold t, say a wrong claim is
"passed" if the checker lets it through at t. Raising t makes passing harder, so the share
of wrong claims passed can only fall as t rises. Pick the SMALLEST t (fewest false alarms
on good claims) for which

        n/(n+1) * (share of calibration wrong claims passed at t)  +  1/(n+1)  <=  alpha.

Then, for a NEW wrong claim drawn from the same source as the calibration claims, the
chance that it is passed is at most alpha, on average over the draw of the calibration
set. The "+1/(n+1)" is the price of having only n examples: with too few of them no
threshold can promise a small alpha (for alpha = 0.05 you need at least 19 wrong claims).

What this does NOT promise
--------------------------
* It assumes new claims look like the calibration claims (the mathematical word is
  "exchangeable"). Real data that differs, such as other kinds of text or a different mix
  of error types, breaks the promise. The outside-data test in EXP-008 shows this happening.
* It is an average over claims, not a promise about any one claim.
* It says nothing about how often GOOD claims are wrongly flagged. That is reported
  separately, because lowering misses always raises false alarms.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class ThresholdChoice:
    threshold: float | None  # None: no candidate threshold can meet alpha with this many examples
    alpha: float
    n_wrong: int
    empirical_risk: float | None  # share of calibration wrong claims passed at the threshold
    bound: float | None  # n/(n+1) * empirical_risk + 1/(n+1)
    minimum_alpha: float  # the smallest alpha this calibration set could ever certify


def risk_at(passed: Callable[[int, float], bool], n: int, threshold: float) -> float:
    return sum(passed(i, threshold) for i in range(n)) / n


def choose_threshold(
    candidates: Sequence[float],
    passed: Callable[[int, float], bool],
    n_wrong: int,
    alpha: float,
) -> ThresholdChoice:
    """Smallest candidate threshold whose corrected risk is at most alpha.

    `passed(i, t)` says whether calibration wrong claim i is passed at threshold t. It must
    never become True again when t grows (checked); that monotonicity is what the
    guarantee rests on.
    """
    if n_wrong <= 0:
        raise ValueError("calibration needs at least one wrong claim")
    ordered = sorted(candidates)
    previous = [True] * n_wrong
    for t in ordered:
        current = [passed(i, t) for i in range(n_wrong)]
        if any(c and not p for c, p in zip(current, previous, strict=True)):
            raise ValueError(f"a claim passed again when the threshold rose to {t}: not monotone")
        previous = current
    minimum_alpha = 1 / (n_wrong + 1)
    for t in ordered:
        risk = risk_at(passed, n_wrong, t)
        bound = n_wrong / (n_wrong + 1) * risk + 1 / (n_wrong + 1)
        if bound <= alpha:
            return ThresholdChoice(t, alpha, n_wrong, risk, bound, minimum_alpha)
    return ThresholdChoice(None, alpha, n_wrong, None, None, minimum_alpha)
