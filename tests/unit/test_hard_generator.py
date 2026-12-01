import json
import random
from decimal import Decimal

import pytest

import assay.bench.generate as g
from assay.bench.generate import FactIndex, FactRef, validate_output
from assay.bench.generate_hard import generate_hard_output, generate_hard_split, long_date
from assay.bench.render import ALT_FORMATS, render_per_share, render_usd, restyle, styles_for
from assay.core.types import Decision, FindingLabel
from assay.eval.run import match_and_score
from assay.extract.extractor import LLMExtractor
from assay.extract.numbers import parse_amount
from assay.llm import Budget, DiskCache, FakeBackend, LLMClient, LLMRequest
from assay.pipeline import Pipeline
from assay.policy.rules import RulePolicy
from assay.verify.numeric import CompanyResolver, FactBookSource, NumericVerifier

B = Decimal(10**9)
METRICS = ("revenue", "net_income", "total_assets", "operating_cash_flow", "capex", "cash")
NAMES = {"AAA": ("AAA", "Alpha"), "BBB": ("BBB", "Beta"), "CCC": ("CCC", "Gamma")}


def make_index() -> FactIndex:
    refs = []
    for ticker, size in {"AAA": 50, "BBB": 80, "CCC": 120}.items():
        for year in (2021, 2022, 2023, 2024, 2025):
            for n, metric in enumerate(METRICS):
                value = Decimal(size) * B * (1 + Decimal(year - 2021) / 9 + Decimal(n) / 5)
                refs.append(
                    FactRef(ticker, metric, year, value, "USD", "X", "acc", "s", f"{year}-09-27")
                )
    return FactIndex(refs)


@pytest.fixture(autouse=True)
def short_names(monkeypatch: pytest.MonkeyPatch) -> None:
    for t, (_, n) in NAMES.items():
        monkeypatch.setitem(g.SHORT_NAMES, t, n)


@pytest.mark.parametrize("fmt", ALT_FORMATS)
def test_restyled_amounts_keep_value_and_precision_and_parse_back(fmt: str) -> None:
    for value in (Decimal("416161000000"), Decimal("380400000"), Decimal("2790000000")):
        for style in styles_for(value):
            base = render_usd(value, style)
            alt = restyle(base, fmt)
            parsed = parse_amount(alt.text)
            assert parsed is not None, alt.text
            assert parsed.value == base.stated_value
            assert parsed.rounding_unit == base.rounding_unit


def test_per_share_can_be_restyled_and_still_parses() -> None:
    base = render_per_share(Decimal("7.455"))
    for fmt in ("usd", "dollars"):
        alt = restyle(base, fmt)
        assert alt.text != base.text
        parsed = parse_amount(alt.text)
        assert parsed is not None and parsed.value == Decimal("7.46")


def test_long_date_has_no_leading_zero() -> None:
    assert long_date("2025-09-07") == "September 7, 2025"


def test_hard_outputs_validate_and_use_every_feature() -> None:
    idx = make_index()
    outputs = generate_hard_split(idx, "dev", ["AAA", "BBB", "CCC"], 120, seed=5)
    assert len(outputs) == 360
    assert [p for o in outputs for p in validate_output(o, idx)] == []
    seen = {f for o in outputs for f in o.features}
    assert seen >= {
        "alt_format",
        "hedge",
        "short_year",
        "date_period",
        "compound",
        "elliptical",
        "distractor",
    }


def test_the_parser_agrees_with_the_generator_on_every_amount() -> None:
    idx = make_index()
    for o in generate_hard_split(idx, "dev", ["AAA", "BBB"], 150, seed=9):
        for c in o.claims:
            parsed = parse_amount(c.text_value)
            assert parsed is not None, c.text_value
            assert parsed.value == c.stated_value
            assert parsed.rounding_unit == c.rounding_unit


def test_hard_generation_is_deterministic() -> None:
    idx = make_index()
    a = generate_hard_split(idx, "dev", ["AAA"], 20, seed=2)
    b = generate_hard_split(idx, "dev", ["AAA"], 20, seed=2)
    assert [o.text for o in a] == [o.text for o in b]


def test_follow_up_sentences_drop_company_and_period() -> None:
    idx = make_index()
    found = False
    for n in range(200):
        out = generate_hard_output(random.Random(n), idx, "dev", f"o{n}", "AAA")
        assert out is not None
        if "elliptical" in out.features:
            found = True
            ellipses = [c for c in out.claims if "Alpha" not in c.sentence]
            assert ellipses, "an elliptical output should have a sentence without the company"
            assert all(c.period_text for c in out.claims)  # inherited period is still recorded
    assert found


def scripted_perfect_extractor(outputs):  # type: ignore[no-untyped-def]
    def respond(req: LLMRequest) -> str:
        paragraph = req.prompt.split("Paragraph:\n", 1)[1].split("\n\nReturn the claims", 1)[0]
        out = next(o for o in outputs if o.text == paragraph)
        return json.dumps(
            {
                "claims": [
                    {
                        "quote": c.sentence,
                        "company": c.company,
                        "metric": c.metric,
                        "period_text": c.period_text,
                        "amount_text": c.text_value,
                    }
                    for c in out.claims
                ]
            }
        )

    return respond


def test_a_perfect_extractor_gets_every_hard_output_right_and_matches_every_claim() -> None:
    import tempfile

    idx = make_index()
    outputs = generate_hard_split(idx, "dev", ["AAA", "BBB", "CCC"], 80, seed=4)
    client = LLMClient(
        FakeBackend(scripted_perfect_extractor(outputs)),
        DiskCache(tempfile.mkdtemp(prefix="assay-hard-")),
        Budget(max_calls=100_000),
    )
    resolver = CompanyResolver(NAMES)
    pipe = Pipeline(
        LLMExtractor(client, "fake"),
        FactBookSource(idx, resolver),
        NumericVerifier(),
        RulePolicy(),
    )
    for o in outputs:
        report = pipe.validate(o.id, o.text)
        assert (report.verdict.decision is Decision.PASS) == (not o.has_error), o.text
        record = json.loads(json.dumps(__import__("dataclasses").asdict(o), default=str))
        scored = match_and_score(record, report, resolver, idx)
        for c in scored.claims:
            assert c.matched
            assert c.metric_ok and c.year_ok and c.company_ok and c.value_ok
            assert (c.finding == "contradicted") == c.gt_incorrect
        assert all(f.label is not FindingLabel.NOT_FOUND for f in report.findings)


def test_a_random_wrong_number_that_equals_a_real_value_elsewhere_is_rejected() -> None:
    import assay.bench.generate as gen
    from assay.bench.inject import Corruption
    from assay.bench.render import render_usd
    from assay.core.types import ErrorType

    idx = make_index()
    ref = idx.get("AAA", "revenue", 2024)
    assert ref is not None
    other_year_value = idx.get("AAA", "revenue", 2023)
    assert other_year_value is not None
    coincidence = Corruption(
        "number_perturb",
        ErrorType.INCORRECT_NUMBER,
        render_usd(other_year_value.value, "billions_1dp"),
        2024,
        "Alpha",
    )
    assert gen._coincides_with_known_value(idx, ref, coincidence)
    unrelated = Corruption(
        "number_perturb",
        ErrorType.INCORRECT_NUMBER,
        render_usd(ref.value * Decimal("3.7"), "billions_1dp"),
        2024,
        "Alpha",
    )
    assert not gen._coincides_with_known_value(idx, ref, unrelated)


def test_hard_outputs_never_contain_ambiguous_number_errors() -> None:
    from assay.bench.render import within_rounding

    idx = make_index()
    for o in generate_hard_split(idx, "dev", ["AAA", "BBB", "CCC"], 120, seed=8):
        for c in o.claims:
            if c.operator in ("number_perturb", "scale_error"):
                others = [v for y, v in idx.years(c.ticker, c.metric).items() if y != c.stated_year]
                others += [
                    r.value
                    for t in idx.tickers()
                    if t != c.ticker and (r := idx.get(t, c.metric, c.stated_year))
                ]
                assert not any(within_rounding(c.stated_value, c.rounding_unit, v) for v in others)
