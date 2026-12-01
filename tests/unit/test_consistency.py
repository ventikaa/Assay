from decimal import Decimal

import pytest

import assay.bench.generate as g
from assay.bench.generate import FactIndex, FactRef, validate_output
from assay.bench.generate_hard import generate_hard_split
from assay.core.types import Claim, ClaimType, ErrorType, FindingLabel
from assay.verify.consistency import ConsistencyChecker
from assay.verify.numeric import CompanyResolver

B = Decimal(10**9)


def index_with_years() -> FactIndex:
    refs = []
    for year in (2024, 2025):
        for n, metric in enumerate(("revenue", "net_income", "total_assets", "capex")):
            refs.append(
                FactRef(
                    "AAA",
                    metric,
                    year,
                    B * (50 + n * 7 + (year - 2024) * 3),
                    "USD",
                    "X",
                    "a",
                    "s",
                    f"{year}-09-27",
                )
            )
    return FactIndex(refs)


def claim(cid: str, value: str, unit: str = "100000000", year: str = "fiscal 2025") -> Claim:
    return Claim(
        id=cid,
        text="t",
        type=ClaimType.NUMERIC,
        entity="Alpha",
        metric="revenue",
        period=year,
        unit="USD",
        value=Decimal(value),
        rounding_unit=Decimal(unit),
    )


def checker() -> ConsistencyChecker:
    return ConsistencyChecker(CompanyResolver({"AAA": ["Alpha"]}), index_with_years())


def test_two_different_amounts_for_the_same_fact_are_flagged_without_any_filing() -> None:
    findings = checker().check([claim("a", "416200000000"), claim("b", "391000000000")])
    assert {f.claim_id for f in findings} == {"a", "b"}
    assert all(
        f.label is FindingLabel.CONTRADICTED and f.error_type is ErrorType.INTERNAL_INCONSISTENCY
        for f in findings
    )


def test_amounts_that_differ_only_by_rounding_are_not_a_conflict() -> None:
    # "$416.2 billion" and "$416,161 million" can both be true of 416,161,000,000
    a = claim("a", "416200000000", "100000000")
    b = claim("b", "416161000000", "1000000")
    assert checker().check([a, b]) == []


def test_the_same_metric_in_different_years_is_not_a_conflict() -> None:
    a = claim("a", "416200000000", year="fiscal 2025")
    b = claim("b", "391000000000", year="fiscal 2024")
    assert checker().check([a, b]) == []


def test_claims_it_cannot_place_are_ignored_not_flagged() -> None:
    stranger = claim("a", "1000000000").model_copy(update={"entity": "Nobody"})
    assert checker().check([stranger, claim("b", "9000000000")]) == []
    no_period = claim("c", "1000000000", year="last year")
    assert checker().check([no_period, claim("d", "9000000000")]) == []


def test_a_single_claim_or_agreeing_claims_are_never_flagged() -> None:
    assert checker().check([claim("a", "416200000000")]) == []
    assert checker().check([claim("a", "416200000000"), claim("b", "416200000000")]) == []


@pytest.fixture(autouse=True)
def names(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(g.SHORT_NAMES, "AAA", "Alpha")


def test_generated_self_contradictions_are_valid_and_labelled_with_their_partner() -> None:
    idx = index_with_years()
    outputs = generate_hard_split(idx, "dev", ["AAA"], 400, seed=3)
    assert [p for o in outputs for p in validate_output(o, idx)] == []
    found = [c for o in outputs for c in o.claims if c.operator == "self_contradict"]
    assert found, "the generator should produce some self-contradictions"
    for c in found:
        assert c.error_type == "internal_inconsistency" and c.label == "incorrect"
        assert c.partner_id is not None
        owner = next(o for o in outputs if any(x.id == c.id for x in o.claims))
        partner = next(x for x in owner.claims if x.id == c.partner_id)
        assert partner.metric == c.metric and partner.stated_year == c.stated_year
        assert partner.label == "correct"  # the partner is the true figure
        assert "self_contradiction" in owner.features
