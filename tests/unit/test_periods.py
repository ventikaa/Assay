from decimal import Decimal

import pytest

from assay.bench.generate import FactIndex, FactRef
from assay.verify.periods import resolve_period


def index() -> FactIndex:
    def ref(ticker: str, year: int, end: str) -> FactRef:
        return FactRef(ticker, "revenue", year, Decimal(10**9), "USD", "X", "a", "s", end)

    return FactIndex(
        [
            ref("AAPL", 2025, "2025-09-27"),
            ref("AAPL", 2024, "2024-09-28"),
            ref("JNJ", 2020, "2021-01-03"),  # a year ending in early January is the year before
            ref("WMT", 2026, "2026-01-31"),
        ]
    )


@pytest.mark.parametrize(
    ("text", "year"),
    [
        ("fiscal 2025", 2025),
        ("fiscal year 2025", 2025),
        ("FY2025", 2025),
        ("FY25", 2025),
        ("fy 25", 2025),
        ("the 2025 fiscal year", 2025),
        ("for 2025", 2025),
    ],
)
def test_year_words(text: str, year: int) -> None:
    assert resolve_period(text, "AAPL", index()) == year


def test_a_date_is_matched_against_the_companys_own_year_ends() -> None:
    idx = index()
    assert resolve_period("the fiscal year ended September 27, 2025", "AAPL", idx) == 2025
    assert resolve_period("year ended September 28, 2024", "AAPL", idx) == 2024
    assert resolve_period("the year ended January 3, 2021", "JNJ", idx) == 2020
    assert resolve_period("as of January 31, 2026", "WMT", idx) == 2026


def test_a_date_a_few_days_off_still_matches_but_a_distant_one_does_not() -> None:
    idx = index()
    assert resolve_period("year ended September 30, 2025", "AAPL", idx) == 2025
    assert resolve_period("year ended June 30, 2025", "AAPL", idx) is None


def test_unknown_company_or_unparseable_text_is_none_not_a_guess() -> None:
    assert resolve_period("year ended September 27, 2025", "ZZZ", index()) is None
    assert resolve_period("last year", "AAPL", index()) is None
    assert resolve_period(None, "AAPL", index()) is None
    assert resolve_period("", "AAPL", index()) is None
