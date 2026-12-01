"""Reading a dollar amount out of text, exactly.

Done in plain code on purpose: a language model asked to turn "$416.2 billion"
into 416200000000 can slip a zero. Code cannot. The model only copies the
amount as written; this module does the arithmetic.

Besides the value, it returns the **rounding unit**: the size of the last digit
the author wrote. "$416.2 billion" -> value 416,200,000,000, unit 100,000,000.

Accepted forms (a currency marker is always required, so a bare "12 million" is not
read as dollars): "$416.2 billion", "$416.2bn", "$416.2B", "$416,161 million",
"$380.4M", "USD 416.2 billion", "416.2 billion dollars", "$7.46".
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal

_NUM = r"(?P<num>\d[\d,]*(?:\.\d+)?)"
_SCALE = r"(?P<scale>trillion|tn|billion|bn|million|mm|thousand|[tbmk])(?![a-z])"
_AMOUNT = re.compile(
    rf"(?P<cur>\$|usd)?\s*{_NUM}\s*(?:{_SCALE})?(?P<tail>\s*(?:us\s+)?dollars?\b)?",
    re.IGNORECASE,
)
_SCALES: dict[str, Decimal] = {
    "trillion": Decimal(10**12),
    "tn": Decimal(10**12),
    "t": Decimal(10**12),
    "billion": Decimal(10**9),
    "bn": Decimal(10**9),
    "b": Decimal(10**9),
    "million": Decimal(10**6),
    "mm": Decimal(10**6),
    "m": Decimal(10**6),
    "thousand": Decimal(10**3),
    "k": Decimal(10**3),
}


@dataclass(frozen=True)
class ParsedAmount:
    value: Decimal
    rounding_unit: Decimal


def parse_amount(text: str) -> ParsedAmount | None:
    """First dollar amount in `text`, or None. Never guesses."""
    for match in _AMOUNT.finditer(text):
        if not (match.group("cur") or match.group("tail")):
            continue  # no currency marker: could be a share count or a percentage
        digits = match.group("num").replace(",", "")
        scale = _SCALES.get((match.group("scale") or "").lower(), Decimal(1))
        decimals = len(digits.split(".")[1]) if "." in digits else 0
        return ParsedAmount(
            value=Decimal(digits) * scale,
            rounding_unit=scale * (Decimal(10) ** -decimals),
        )
    return None
