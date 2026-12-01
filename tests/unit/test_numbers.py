import random
from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st

from assay.bench.render import render_per_share, render_usd, styles_for
from assay.extract.numbers import parse_amount


@pytest.mark.parametrize(
    ("text", "value", "unit"),
    [
        ("$416.2 billion", "416200000000", "100000000"),
        ("$416,161 million", "416161000000", "1000000"),
        ("$7.46", "7.46", "0.01"),
        ("revenue of $2.79 billion in fiscal 2021", "2790000000", "10000000"),
        ("$5 billion", "5000000000", "1000000000"),
        ("$1.5 TRILLION", "1500000000000", "100000000000"),
        ("$416.2bn", "416200000000", "100000000"),
        ("$416.2B", "416200000000", "100000000"),
        ("$380.4M", "380400000", "100000"),
        ("USD 416.2 billion", "416200000000", "100000000"),
        ("usd416.2 billion", "416200000000", "100000000"),
        ("416.2 billion dollars", "416200000000", "100000000"),
        ("about $416 billion", "416000000000", "1000000000"),
        ("$1.2tn", "1200000000000", "100000000000"),
    ],
)
def test_parses_value_and_rounding_unit(text: str, value: str, unit: str) -> None:
    parsed = parse_amount(text)
    assert parsed is not None
    assert parsed.value == Decimal(value)
    assert parsed.rounding_unit == Decimal(unit)


@pytest.mark.parametrize(
    "text",
    ["no number here", "revenue grew 12%", "416.2 billion", "", "12 million shares", "5B units"],
)
def test_no_dollar_amount_returns_none(text: str) -> None:
    assert parse_amount(text) is None


@given(
    st.integers(min_value=1_000_000, max_value=9_000_000_000_000),
    st.integers(min_value=0, max_value=10_000),
)
def test_rendering_then_parsing_round_trips(whole: int, seed: int) -> None:
    value = Decimal(whole)
    options = styles_for(value)
    if not options:
        return
    style = random.Random(seed).choice(options)
    rendered = render_usd(value, style)
    parsed = parse_amount(rendered.text)
    assert parsed is not None
    assert parsed.value == rendered.stated_value
    assert parsed.rounding_unit == rendered.rounding_unit


@given(st.decimals(min_value=Decimal("0.01"), max_value=Decimal("9999"), places=3))
def test_per_share_round_trips(value: Decimal) -> None:
    rendered = render_per_share(value)
    parsed = parse_amount(rendered.text)
    assert parsed is not None
    assert parsed.value == rendered.stated_value
    assert parsed.rounding_unit == Decimal("0.01")


def test_a_bare_scale_letter_inside_a_word_is_not_a_scale() -> None:
    parsed = parse_amount("$7.46 by year end")
    assert parsed is not None
    assert parsed.value == Decimal("7.46")  # the 'b' of 'by' must not read as billions


def test_first_real_amount_wins_over_earlier_bare_numbers() -> None:
    parsed = parse_amount("In fiscal 2025, revenue was $416.2 billion.")
    assert parsed is not None
    assert parsed.value == Decimal("416200000000")
