"""The metrics the benchmark talks about, and the XBRL tags that can carry them.

A **metric** is a human idea ("revenue"). An **XBRL concept** is a tag a company
used to report it ("RevenueFromContractWithCustomerExcludingAssessedTax").
Companies pick different tags, and the same company changes tags over time, so
each metric lists several candidate concepts in priority order.

Rule (decision 0002): this table is built looking at DEV companies first, then
CALIBRATION companies. It is not changed after seeing test-company results.

Only genuine aliases belong in one list. A tag with a different MEANING (for
example `ProfitLoss`, which includes minority owners' share, versus
`NetIncomeLoss`, which does not) is not an alias and must not be added as one.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Literal

ALIAS_TABLE_VERSION = "2026-12-01.2"


@dataclass(frozen=True)
class Metric:
    name: str
    label: str  # how an agent would say it in prose
    kind: Literal["duration", "instant"]  # flow over a year vs snapshot at year end
    unit: str  # "USD" or "USD/shares"
    concepts: tuple[str, ...]  # priority order: first one with data wins


METRICS: dict[str, Metric] = {
    m.name: m
    for m in (
        Metric(
            "revenue",
            "revenue",
            "duration",
            "USD",
            (
                "RevenueFromContractWithCustomerExcludingAssessedTax",
                "RevenueFromContractWithCustomerIncludingAssessedTax",
                "Revenues",
                "SalesRevenueNet",
            ),
        ),
        Metric("gross_profit", "gross profit", "duration", "USD", ("GrossProfit",)),
        Metric(
            "operating_income",
            "operating income",
            "duration",
            "USD",
            ("OperatingIncomeLoss",),
        ),
        Metric("net_income", "net income", "duration", "USD", ("NetIncomeLoss",)),
        Metric(
            "eps_diluted",
            "diluted earnings per share",
            "duration",
            "USD/shares",
            ("EarningsPerShareDiluted",),
        ),
        Metric(
            "operating_cash_flow",
            "cash flow from operating activities",
            "duration",
            "USD",
            ("NetCashProvidedByUsedInOperatingActivities",),
        ),
        Metric(
            "capex",
            "capital expenditures",
            "duration",
            "USD",
            ("PaymentsToAcquirePropertyPlantAndEquipment",),
        ),
        Metric("total_assets", "total assets", "instant", "USD", ("Assets",)),
        Metric(
            "cash",
            "cash and cash equivalents",
            "instant",
            "USD",
            ("CashAndCashEquivalentsAtCarryingValue",),
        ),
        Metric(
            "stockholders_equity",
            "stockholders' equity",
            "instant",
            "USD",
            ("StockholdersEquity",),
        ),
        # Different meaning from stockholders_equity (includes minority owners' share),
        # so it is its own metric and not an alias. Some companies only report this one.
        Metric(
            "total_equity",
            "total equity",
            "instant",
            "USD",
            ("StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",),
        ),
    )
}

# Used only to find each company's fiscal-year boundaries. Any annual-length period
# reported under one of these marks a fiscal year end.
ANCHOR_CONCEPTS = (
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "Revenues",
    "SalesRevenueNet",
    "NetIncomeLoss",
    "OperatingIncomeLoss",
)


def alias_table_fingerprint() -> str:
    """A short fingerprint of the whole table (metrics, concepts, order, anchors).

    Changing any concept, its priority, a unit or an anchor changes the fingerprint.
    `bench/alias_table.lock` records the frozen value, and a test fails if the two
    differ, so the table cannot be edited by accident after the freeze.
    """
    payload = {
        "metrics": [asdict(m) for m in METRICS.values()],
        "anchors": list(ANCHOR_CONCEPTS),
    }
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
