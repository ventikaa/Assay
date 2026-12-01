"""Naming fiscal years the way companies do.

A fiscal year is named by the calendar year it mostly belongs to, or ends in. The
SEC's `fy` field is NOT reliable for this (it is the year of the FILING), so we
derive the label from the period's end date.

Convention used by the companies in this benchmark:
  * Most companies name the fiscal year by the calendar year it ENDS in
    (Apple's year ended Sept 27 2025 is fiscal 2025; Walmart's year ended
    Jan 31 2026 is fiscal 2026).
  * 52/53-week calendar-style years can end in the first days of January
    (Johnson & Johnson's year ended Jan 3 2021 is fiscal 2020). If a year ends
    in the first week of January it belongs to the year that just finished.
"""

from __future__ import annotations

from datetime import date

EARLY_JANUARY_LAST_DAY = 7


def fiscal_year_label(end: str) -> int:
    d = date.fromisoformat(end)
    if d.month == 1 and d.day <= EARLY_JANUARY_LAST_DAY:
        return d.year - 1
    return d.year
