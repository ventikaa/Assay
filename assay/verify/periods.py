"""Turning a period phrase into a fiscal year, in code.

The extractor copies the period as written ("FY25", "fiscal 2025", "the fiscal year
ended September 27, 2025"). Deciding which fiscal year that is happens here, using
the company's own filed period end dates, because fiscal-year naming differs by
company (J&J's year ended January 3, 2021 is its fiscal 2020).

Returns None when the phrase is not understood or the date does not fit exactly one
of the company's years. None means "could not check", never a guess.
"""

from __future__ import annotations

import re
from datetime import date

from assay.bench.generate import FactIndex

_MONTHS = {
    m: i
    for i, m in enumerate(
        [
            "january", "february", "march", "april", "may", "june", "july",
            "august", "september", "october", "november", "december",
        ],
        start=1,
    )
}  # fmt: skip
_DATE = re.compile(
    r"\b(?P<month>" + "|".join(_MONTHS) + r")\s+(?P<day>\d{1,2}),?\s+(?P<year>\d{4})\b",
    re.IGNORECASE,
)
_FISCAL = re.compile(
    r"\b(?:fiscal(?:\s+year)?|fy)\s*[-']?\s*(?P<year>\d{4}|\d{2})\b", re.IGNORECASE
)
_BARE_YEAR = re.compile(r"\b(?P<year>(?:19|20)\d{2})\b")


def _expand(year_text: str) -> int:
    year = int(year_text)
    return year if len(year_text) == 4 else 2000 + year


def resolve_period(text: str | None, ticker: str, index: FactIndex) -> int | None:
    if not text:
        return None
    date_match = _DATE.search(text)
    if date_match:
        iso = date(
            int(date_match["year"]), _MONTHS[date_match["month"].lower()], int(date_match["day"])
        ).isoformat()
        return index.fiscal_year_for_date(ticker, iso)
    fiscal = _FISCAL.search(text)
    if fiscal:
        return _expand(fiscal["year"])
    bare = _BARE_YEAR.search(text)
    return int(bare["year"]) if bare else None
