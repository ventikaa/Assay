from decimal import Decimal
from typing import Any

import pytest

from assay.bench import Status, annual_periods, fiscal_year_label, resolve_metric
from assay.evidence.xbrl import FactStore

CIK = "1"


def entry(
    end: str,
    val: Any,
    start: str | None = None,
    filed: str = "2025-01-01",
    accn: str = "a",
) -> dict[str, Any]:
    e: dict[str, Any] = {"end": end, "val": val, "filed": filed, "accn": accn, "form": "10-K"}
    if start:
        e["start"] = start
    return e


def store_with(facts: dict[str, dict[str, list[dict[str, Any]]]]) -> FactStore:
    """facts: {concept: {unit: [entries]}}"""
    store = FactStore()
    store.ingest_companyfacts(
        CIK, {"facts": {"us-gaap": {c: {"units": u} for c, u in facts.items()}}}
    )
    return store


YEAR_A = ("2023-10-01", "2024-09-28")
YEAR_B = ("2024-09-29", "2025-09-27")


@pytest.mark.parametrize(
    ("end", "label"),
    [
        ("2025-09-27", 2025),  # Apple-style: named by the year it ends in
        ("2026-01-31", 2026),  # Walmart-style: January year end
        ("2026-01-25", 2026),  # NVIDIA-style
        ("2021-01-03", 2020),  # J&J-style: early-January end belongs to the prior year
        ("2025-12-31", 2025),
        ("2026-10-03", 2026),  # Disney-style 53-week year
    ],
)
def test_fiscal_year_labels(end: str, label: int) -> None:
    assert fiscal_year_label(end) == label


def test_annual_periods_ignore_quarters() -> None:
    store = store_with(
        {
            "Revenues": {
                "USD": [
                    entry(YEAR_A[1], 10, YEAR_A[0]),
                    entry("2024-12-28", 3, "2024-09-29"),  # a quarter
                ]
            }
        }
    )
    assert annual_periods(store, CIK) == [YEAR_A]


def test_simple_year_resolves_with_provenance() -> None:
    store = store_with(
        {"Revenues": {"USD": [entry(YEAR_A[1], 100, YEAR_A[0], filed="2024-11-01", accn="x1")]}}
    )
    row = resolve_metric(store, CIK, "revenue")[0]
    assert row.status is Status.OK
    assert row.value == Decimal("100")
    assert row.fiscal_year == 2024
    assert row.concept == "Revenues"
    assert row.accession == "x1"


def test_same_value_in_several_filings_is_fine() -> None:
    store = store_with(
        {
            "Revenues": {
                "USD": [
                    entry(YEAR_A[1], 100, YEAR_A[0], filed="2024-11-01"),
                    entry(YEAR_A[1], 100, YEAR_A[0], filed="2025-11-01"),
                ]
            }
        }
    )
    assert resolve_metric(store, CIK, "revenue")[0].status is Status.OK


def test_restated_value_is_excluded_not_guessed() -> None:
    store = store_with(
        {
            "Revenues": {
                "USD": [
                    entry(YEAR_A[1], 100, YEAR_A[0], filed="2024-11-01"),
                    entry(YEAR_A[1], 105, YEAR_A[0], filed="2025-11-01"),
                ]
            }
        }
    )
    row = resolve_metric(store, CIK, "revenue")[0]
    assert row.status is Status.RESTATED
    assert row.value is None


def test_concept_change_over_time_is_followed() -> None:
    store = store_with(
        {
            "SalesRevenueNet": {"USD": [entry(YEAR_A[1], 100, YEAR_A[0])]},
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "USD": [entry(YEAR_B[1], 120, YEAR_B[0])]
            },
        }
    )
    rows = resolve_metric(store, CIK, "revenue")
    assert [(r.fiscal_year, r.concept) for r in rows] == [
        (2024, "SalesRevenueNet"),
        (2025, "RevenueFromContractWithCustomerExcludingAssessedTax"),
    ]


def test_two_concepts_that_disagree_are_ambiguous() -> None:
    store = store_with(
        {
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "USD": [entry(YEAR_A[1], 100, YEAR_A[0])]
            },
            "Revenues": {"USD": [entry(YEAR_A[1], 130, YEAR_A[0])]},
        }
    )
    assert resolve_metric(store, CIK, "revenue")[0].status is Status.AMBIGUOUS


def test_two_concepts_that_agree_are_fine() -> None:
    store = store_with(
        {
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "USD": [entry(YEAR_A[1], 100, YEAR_A[0])]
            },
            "Revenues": {"USD": [entry(YEAR_A[1], 100, YEAR_A[0])]},
        }
    )
    row = resolve_metric(store, CIK, "revenue")[0]
    assert row.status is Status.OK
    assert row.concept == "RevenueFromContractWithCustomerExcludingAssessedTax"


def test_missing_metric_is_reported_as_missing() -> None:
    store = store_with({"Revenues": {"USD": [entry(YEAR_A[1], 100, YEAR_A[0])]}})
    row = resolve_metric(store, CIK, "gross_profit")[0]
    assert row.status is Status.MISSING


def test_instant_metric_uses_fiscal_year_end_date() -> None:
    store = store_with(
        {
            "Revenues": {"USD": [entry(YEAR_A[1], 100, YEAR_A[0])]},
            "Assets": {"USD": [entry(YEAR_A[1], 999), entry("2024-06-29", 888)]},
        }
    )
    rows = resolve_metric(store, CIK, "total_assets")
    assert len(rows) == 1
    assert rows[0].value == Decimal("999")
    assert rows[0].period_start is None


def test_eps_uses_per_share_unit_and_keeps_exact_decimals() -> None:
    store = store_with(
        {
            "Revenues": {"USD": [entry(YEAR_A[1], 100, YEAR_A[0])]},
            "EarningsPerShareDiluted": {"USD/shares": [entry(YEAR_A[1], 7.46, YEAR_A[0])]},
        }
    )
    assert resolve_metric(store, CIK, "eps_diluted")[0].value == Decimal("7.46")


def test_last_n_years_limits_the_window() -> None:
    store = store_with(
        {"Revenues": {"USD": [entry(YEAR_A[1], 100, YEAR_A[0]), entry(YEAR_B[1], 110, YEAR_B[0])]}}
    )
    rows = resolve_metric(store, CIK, "revenue", last_n_years=1)
    assert [r.fiscal_year for r in rows] == [2025]


def test_rounded_numbers_in_non_annual_forms_do_not_look_like_restatements() -> None:
    rounded = entry(YEAR_A[1], 5_408_000_000, YEAR_A[0], filed="2026-04-16")
    rounded["form"] = "DEF 14A"  # a proxy statement repeating the figure, rounded
    store = store_with(
        {
            "NetIncomeLoss": {
                "USD": [
                    entry(YEAR_A[1], 5_407_990_000, YEAR_A[0], filed="2025-01-27"),
                    rounded,
                ]
            },
            "Revenues": {"USD": [entry(YEAR_A[1], 1, YEAR_A[0])]},
        }
    )
    row = resolve_metric(store, CIK, "net_income")[0]
    assert row.status is Status.OK
    assert row.value == Decimal("5407990000")


def test_a_value_reported_only_outside_annual_reports_is_missing() -> None:
    quarterly = entry(YEAR_A[1], 999)
    quarterly["form"] = "10-Q"
    store = store_with(
        {
            "Revenues": {"USD": [entry(YEAR_A[1], 100, YEAR_A[0])]},
            "Assets": {"USD": [quarterly]},
        }
    )
    assert resolve_metric(store, CIK, "total_assets")[0].status is Status.MISSING
