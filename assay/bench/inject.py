"""Error operators: ways of making a correct claim wrong, with a guarantee.

Each operator takes a correct claim description and returns a corrupted version,
or None if it cannot make a *provable* error. "Provable" means: the stated number,
after rounding, lies OUTSIDE the rounding interval around the true value. So a
claim labelled incorrect is always genuinely incorrect, never a rounding quirk.

Operators (error type in brackets):
  number_perturb  wrong number, at a chosen difficulty            [incorrect_number]
  scale_error     off by a factor of 1000 (10 for per-share)      [incorrect_number]
  period_shift    right number, wrong fiscal year                 [temporal_error]
  entity_swap     another company's number for the same period    [misattribution]
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from decimal import Decimal

from assay.bench.render import (
    Rendered,
    choose_style,
    render_for_unit,
    styles_for,
    within_rounding,
)
from assay.core.types import ErrorType

# Perturbation size bands (fraction of the true value). Smaller is harder to catch.
DIFFICULTY_BANDS: dict[str, tuple[float, float]] = {
    "small": (0.02, 0.05),
    "medium": (0.05, 0.15),
    "large": (0.15, 0.50),
}


@dataclass(frozen=True)
class Corruption:
    operator: str
    error_type: ErrorType
    rendered: Rendered  # what the corrupted text says
    stated_year: int  # the fiscal year the text names
    stated_company: str  # the company the text names
    difficulty: str | None = None
    value_source: str | None = None  # where the stated number really came from


def _provable(rendered: Rendered, true_value: Decimal) -> bool:
    return not within_rounding(rendered.stated_value, rendered.rounding_unit, true_value)


def number_perturb(
    rng: random.Random,
    true_value: Decimal,
    unit: str,
    style: str,
    company: str,
    year: int,
    difficulty: str,
) -> Corruption | None:
    low, high = DIFFICULTY_BANDS[difficulty]
    for _ in range(30):
        fraction = Decimal(str(round(rng.uniform(low, high), 4)))
        sign = rng.choice((Decimal(1), Decimal(-1)))
        candidate = true_value * (Decimal(1) + sign * fraction)
        if candidate <= 0:
            continue
        try:
            rendered = render_for_unit(candidate, unit, style)
        except ValueError:
            continue
        if _provable(rendered, true_value):
            return Corruption(
                "number_perturb",
                ErrorType.INCORRECT_NUMBER,
                rendered,
                year,
                company,
                difficulty=difficulty,
            )
    return None


def scale_error(
    rng: random.Random,
    true_value: Decimal,
    unit: str,
    company: str,
    year: int,
) -> Corruption | None:
    factor = Decimal(10) if unit == "USD/shares" else Decimal(1000)
    options = [true_value * factor, true_value / factor]
    rng.shuffle(options)
    for candidate in options:
        if unit == "USD/shares":
            rendered = render_for_unit(candidate, unit, "per_share")
        else:
            if not styles_for(candidate):
                continue
            rendered = render_for_unit(candidate, unit, choose_style(candidate, rng))
        if _provable(rendered, true_value):
            return Corruption("scale_error", ErrorType.INCORRECT_NUMBER, rendered, year, company)
    return None


def period_shift(
    rng: random.Random,
    true_value: Decimal,
    unit: str,
    style: str,
    company: str,
    year: int,
    other_years: dict[int, Decimal],
) -> Corruption | None:
    years = [y for y in other_years if y != year]
    rng.shuffle(years)
    # prefer adjacent years: that is the realistic mistake
    years.sort(key=lambda y: abs(y - year))
    for other in years[:3]:
        try:
            rendered = render_for_unit(other_years[other], unit, style)
        except ValueError:
            continue
        if _provable(rendered, true_value):
            return Corruption(
                "period_shift",
                ErrorType.TEMPORAL_ERROR,
                rendered,
                year,
                company,
                value_source=f"fiscal {other}",
            )
    return None


def entity_swap(
    rng: random.Random,
    true_value: Decimal,
    unit: str,
    style: str,
    company: str,
    year: int,
    others: dict[str, Decimal],
) -> Corruption | None:
    names = list(others)
    rng.shuffle(names)
    for other in names:
        try:
            rendered = render_for_unit(others[other], unit, style)
        except ValueError:
            continue
        if _provable(rendered, true_value):
            return Corruption(
                "entity_swap",
                ErrorType.MISATTRIBUTION,
                rendered,
                year,
                company,
                value_source=other,
            )
    return None
