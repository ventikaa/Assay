import random
from decimal import Decimal

import pytest

from assay.bench.generate import (
    FactIndex,
    FactRef,
    generate_output,
    generate_split,
    validate_output,
)
from assay.bench.inject import number_perturb, period_shift, scale_error
from assay.bench.render import (
    render_per_share,
    render_usd,
    styles_for,
    within_rounding,
)

B = Decimal(10**9)


def test_billions_one_decimal_rounds_half_up_and_reports_precision() -> None:
    r = render_usd(Decimal("416161000000"), "billions_1dp")
    assert r.text == "$416.2 billion"
    assert r.stated_value == Decimal("416200000000")
    assert r.rounding_unit == Decimal("100000000")


def test_millions_with_thousands_separator() -> None:
    r = render_usd(Decimal("416161000000"), "millions_int")
    assert r.text == "$416,161 million"
    assert r.rounding_unit == Decimal("1000000")


def test_per_share_keeps_cents() -> None:
    r = render_per_share(Decimal("7.455"))
    assert r.text == "$7.46"
    assert r.rounding_unit == Decimal("0.01")


def test_correct_rounding_is_inside_the_interval_and_a_far_value_is_not() -> None:
    true = Decimal("416161000000")
    r = render_usd(true, "billions_1dp")
    assert within_rounding(r.stated_value, r.rounding_unit, true)
    assert not within_rounding(r.stated_value, r.rounding_unit, Decimal("420000000000"))


def test_small_values_have_no_dollar_style() -> None:
    assert styles_for(Decimal("500000")) == ()


@pytest.mark.parametrize("difficulty", ["small", "medium", "large"])
def test_number_perturb_is_provably_wrong_at_every_difficulty(difficulty: str) -> None:
    true = Decimal("416161000000")
    for seed in range(40):
        c = number_perturb(
            random.Random(seed), true, "USD", "billions_1dp", "Apple", 2025, difficulty
        )
        assert c is not None
        assert not within_rounding(c.rendered.stated_value, c.rendered.rounding_unit, true)


def test_scale_error_is_off_by_a_thousand() -> None:
    true = Decimal("416161000000")
    c = scale_error(random.Random(1), true, "USD", "Apple", 2025)
    assert c is not None
    ratio = c.rendered.stated_value / true
    assert ratio in (Decimal("0.001"), Decimal(1000)) or abs(ratio - Decimal("0.001")) < Decimal(
        "0.0001"
    )


def test_period_shift_returns_another_years_number() -> None:
    years = {2024: Decimal("391035000000"), 2025: Decimal("416161000000")}
    c = period_shift(random.Random(1), years[2025], "USD", "billions_1dp", "Apple", 2025, years)
    assert c is not None
    assert c.value_source == "fiscal 2024"
    assert c.stated_year == 2025  # the text still names 2025


def test_period_shift_gives_up_when_years_are_indistinguishable() -> None:
    years = {2024: Decimal("416170000000"), 2025: Decimal("416161000000")}
    assert (
        period_shift(random.Random(1), years[2025], "USD", "billions_1dp", "Apple", 2025, years)
        is None
    )


# ---------- whole-output generation on a synthetic fact index ----------


def synthetic_index() -> FactIndex:
    refs: list[FactRef] = []
    metrics = ("revenue", "net_income", "total_assets", "operating_cash_flow", "capex")
    base = {"AAA": Decimal(50), "BBB": Decimal(80), "CCC": Decimal(120)}
    for ticker, size in base.items():
        for year in (2022, 2023, 2024, 2025):
            for n, metric in enumerate(metrics):
                value = size * B * (Decimal(1) + Decimal(year - 2022) / 10 + Decimal(n) / 7)
                refs.append(
                    FactRef(
                        ticker, metric, year, value, "USD", "X", "acc", "2024-01-01", "2024-12-31"
                    )
                )
    return FactIndex(refs)


def test_generation_is_deterministic(monkeypatch: pytest.MonkeyPatch) -> None:
    import assay.bench.generate as g

    monkeypatch.setitem(g.SHORT_NAMES, "AAA", "Alpha")
    monkeypatch.setitem(g.SHORT_NAMES, "BBB", "Beta")
    monkeypatch.setitem(g.SHORT_NAMES, "CCC", "Gamma")
    idx = synthetic_index()
    a = generate_split(idx, "dev", ["AAA", "BBB"], 5, seed=3)
    b = generate_split(idx, "dev", ["AAA", "BBB"], 5, seed=3)
    assert [o.text for o in a] == [o.text for o in b]


def test_every_generated_output_passes_validation(monkeypatch: pytest.MonkeyPatch) -> None:
    import assay.bench.generate as g

    monkeypatch.setitem(g.SHORT_NAMES, "AAA", "Alpha")
    monkeypatch.setitem(g.SHORT_NAMES, "BBB", "Beta")
    monkeypatch.setitem(g.SHORT_NAMES, "CCC", "Gamma")
    idx = synthetic_index()
    outputs = generate_split(idx, "dev", ["AAA", "BBB", "CCC"], 60, seed=11)
    assert len(outputs) == 180
    assert [p for o in outputs for p in validate_output(o, idx)] == []
    bad = [o for o in outputs if o.has_error]
    assert 0.3 < len(bad) / len(outputs) < 0.7
    operators = {c.operator for o in outputs for c in o.claims if c.operator}
    assert operators == {"number_perturb", "scale_error", "period_shift", "entity_swap"}


def test_clean_outputs_contain_only_correct_claims(monkeypatch: pytest.MonkeyPatch) -> None:
    import assay.bench.generate as g

    monkeypatch.setitem(g.SHORT_NAMES, "AAA", "Alpha")
    idx = synthetic_index()
    for n in range(40):
        out = generate_output(random.Random(n), idx, "dev", f"o{n}", "AAA", p_bad=0.0)
        assert out is not None
        assert not out.has_error
        assert all(c.label == "correct" for c in out.claims)


def test_validator_catches_a_tampered_label(monkeypatch: pytest.MonkeyPatch) -> None:
    import assay.bench.generate as g

    monkeypatch.setitem(g.SHORT_NAMES, "AAA", "Alpha")
    idx = synthetic_index()
    out = generate_output(random.Random(1), idx, "dev", "o1", "AAA", p_bad=0.0)
    assert out is not None
    out.claims[0].label = "incorrect"
    assert validate_output(out, idx)


def test_validator_catches_a_wrong_true_value(monkeypatch: pytest.MonkeyPatch) -> None:
    import assay.bench.generate as g

    monkeypatch.setitem(g.SHORT_NAMES, "AAA", "Alpha")
    idx = synthetic_index()
    out = generate_output(random.Random(1), idx, "dev", "o1", "AAA", p_bad=0.0)
    assert out is not None
    out.claims[0].true_value = out.claims[0].true_value + 1
    assert any("fact book" in p for p in validate_output(out, idx))


def test_two_periods_with_one_label_are_dropped_not_guessed() -> None:
    a = FactRef("AAA", "revenue", 2024, Decimal(1), "USD", "X", "a", "s", "2024-01-03")
    b = FactRef("AAA", "revenue", 2024, Decimal(2), "USD", "X", "b", "s", "2024-12-28")
    idx = FactIndex([a, b])
    assert idx.get("AAA", "revenue", 2024) is None
    assert idx.dropped_collisions == 1


def test_rounding_interval_edge_is_exactly_half_a_unit() -> None:
    stated, unit = Decimal("416200000000"), Decimal("100000000")  # "$416.2 billion"
    half = unit / 2
    assert within_rounding(stated, unit, stated + half)  # exactly on the edge: inside
    assert within_rounding(stated, unit, stated - half)
    assert not within_rounding(stated, unit, stated + half + 1)  # one dollar past: outside
    assert not within_rounding(stated, unit, stated - half - 1)
    assert not within_rounding(stated, unit, stated + unit)  # a full unit away: outside
