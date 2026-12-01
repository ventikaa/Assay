"""Turning a number into prose, and remembering how precise the prose is.

"$416.2 billion" does not say 416,200,000,000. It says "somewhere within half of
0.1 billion of that". Every rendering therefore returns three things:
  * the text an agent would write,
  * the **stated value** (the number the text actually means, after rounding),
  * the **rounding unit** (the size of the last digit written).
A true value counts as matching if it lies within half a rounding unit of the
stated value. The same rule is used to label claims here and to verify them later.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

BILLION = Decimal(10**9)
MILLION = Decimal(10**6)

USD_STYLES_BIG = ("billions_1dp", "billions_2dp", "millions_int")  # values of 1e9 and up
USD_STYLES_MID = ("millions_1dp", "millions_int")  # values from 1e6 up to 1e9


@dataclass(frozen=True)
class Rendered:
    text: str
    stated_value: Decimal  # in base units: dollars, or dollars per share
    rounding_unit: Decimal  # size of the last written digit, in base units
    style: str


def within_rounding(stated: Decimal, rounding_unit: Decimal, true_value: Decimal) -> bool:
    """Does the true value fall inside the interval the stated number implies?"""
    return abs(true_value - stated) <= rounding_unit / 2


def _round(value: Decimal, places: str) -> Decimal:
    return value.quantize(Decimal(places), rounding=ROUND_HALF_UP)


def render_usd(value: Decimal, style: str) -> Rendered:
    """Render a positive dollar amount in the given style."""
    if style == "billions_1dp":
        q = _round(value / BILLION, "0.1")
        return Rendered(f"${q:,} billion", q * BILLION, BILLION / 10, style)
    if style == "billions_2dp":
        q = _round(value / BILLION, "0.01")
        return Rendered(f"${q:,} billion", q * BILLION, BILLION / 100, style)
    if style == "millions_int":
        q = _round(value / MILLION, "1")
        return Rendered(f"${q:,} million", q * MILLION, MILLION, style)
    if style == "millions_1dp":
        q = _round(value / MILLION, "0.1")
        return Rendered(f"${q:,} million", q * MILLION, MILLION / 10, style)
    raise ValueError(f"unknown style: {style}")


def render_per_share(value: Decimal) -> Rendered:
    q = _round(value, "0.01")
    return Rendered(f"${q}", q, Decimal("0.01"), "per_share")


def styles_for(value: Decimal) -> tuple[str, ...]:
    if value >= BILLION:
        return USD_STYLES_BIG
    if value >= MILLION:
        return USD_STYLES_MID
    return ()  # too small to render sensibly; such facts are skipped by the generator


def choose_style(value: Decimal, rng: random.Random) -> str:
    options = styles_for(value)
    if not options:
        raise ValueError("value too small to render in dollars")
    return rng.choice(options)


def render_for_unit(value: Decimal, unit: str, style: str) -> Rendered:
    if unit == "USD/shares":
        return render_per_share(value)
    return render_usd(value, style)


_BIG = re.compile(r"^\$(?P<n>[\d,.]+) (?P<w>billion|million)$")
ALT_FORMATS = ("short_bn", "short_B", "usd", "dollars")


def restyle(rendered: Rendered, fmt: str) -> Rendered:
    """Write the same amount a different way. Value and precision never change.

    "$416.2 billion" can become "$416.2bn", "$416.2B", "USD 416.2 billion" or
    "416.2 billion dollars". Per-share amounts can become "USD 7.46". Anything that
    does not fit the pattern is returned unchanged.
    """
    if fmt == "plain":
        return rendered
    match = _BIG.match(rendered.text)
    if match:
        n, w = match["n"], match["w"]
        short = "bn" if w == "billion" else "M"
        text = {
            "short_bn": f"${n}{short}",
            "short_B": f"${n}{'B' if w == 'billion' else 'M'}",
            "usd": f"USD {n} {w}",
            "dollars": f"{n} {w} dollars",
        }.get(fmt)
    elif rendered.style == "per_share" and fmt in ("usd", "dollars"):
        number = rendered.text.lstrip("$")
        text = f"USD {number}" if fmt == "usd" else f"{number} dollars"
    else:
        text = None
    if text is None:
        return rendered
    return Rendered(text, rendered.stated_value, rendered.rounding_unit, rendered.style)
