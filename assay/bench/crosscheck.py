"""Cross-check trusted values against the filing document itself.

The fact book comes from the SEC's "company facts" JSON. A filing's main HTML file
(inline XBRL) carries the same figures as the company printed them, each wrapped in
a tag with its concept name, period and scale. This module re-reads the figure from
that document, by a different route, and compares it to our trusted value.

It also captures the printed row ("Net income  $ 93,736  $ 97,150 ...") so a person
can see at a glance that the number sits on the line the metric names.

What this proves: our value is the number the company tagged and printed for that
period. What it does not prove: that the metric name we chose is the right concept
for the idea. The row-label check below is a heuristic that helps, not a guarantee.
"""

from __future__ import annotations

import argparse
import html
import json
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from assay.bench.spotcheck import sample_outputs
from assay.evidence.sec import SecClient

_CONTEXT = re.compile(
    r"<xbrli:context\b[^>]*\bid=\"([^\"]+)\"[^>]*>(.*?)</xbrli:context>", re.S | re.I
)
_NONFRACTION = re.compile(r"<ix:nonfraction\b([^>]*)>(.*?)</ix:nonfraction>", re.S | re.I)
_ATTR = re.compile(r"([\w:.-]+)\s*=\s*\"([^\"]*)\"")
_TAGS = re.compile(r"<[^>]+>")

# words expected on the printed line for each metric (a heuristic, not proof)
LABEL_WORDS: dict[str, tuple[str, ...]] = {
    "revenue": ("revenue", "sales"),
    "gross_profit": ("gross",),
    "operating_income": ("operating", "income from operations"),
    "net_income": ("net income", "net earnings", "net (loss)", "net loss"),
    "eps_diluted": ("diluted",),
    "operating_cash_flow": ("operating activities", "operations"),
    "capex": ("property", "capital expenditure", "plant", "equipment"),
    "total_assets": ("total assets",),
    "cash": ("cash",),
    "stockholders_equity": ("equity", "stockholders", "shareholders"),
    "total_equity": ("equity",),
}


@dataclass(frozen=True)
class Context:
    start: str | None
    end: str
    has_dimensions: bool


@dataclass(frozen=True)
class IxFact:
    concept: str
    value: Decimal
    context: Context
    printed: str
    row_text: str


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(_TAGS.sub(" ", fragment))).strip()


def parse_contexts(doc: str) -> dict[str, Context]:
    contexts: dict[str, Context] = {}
    for cid, body in _CONTEXT.findall(doc):
        instant = re.search(r"<xbrli:instant>([^<]+)</xbrli:instant>", body, re.I)
        start = re.search(r"<xbrli:startdate>([^<]+)</xbrli:startdate>", body, re.I)
        end = re.search(r"<xbrli:enddate>([^<]+)</xbrli:enddate>", body, re.I)
        dims = bool(re.search(r"explicitmember|typedmember", body, re.I))
        if instant:
            contexts[cid] = Context(None, instant.group(1).strip(), dims)
        elif start and end:
            contexts[cid] = Context(start.group(1).strip(), end.group(1).strip(), dims)
    return contexts


def _row_text(doc: str, position: int) -> str:
    row_start = doc.lower().rfind("<tr", 0, position)
    row_end = doc.lower().find("</tr>", position)
    if row_start < 0 or row_end < 0 or row_end - row_start > 6000:
        return ""
    return _text(doc[row_start:row_end])[:200]


def parse_ixbrl(doc: str) -> list[IxFact]:
    contexts = parse_contexts(doc)
    facts: list[IxFact] = []
    for match in _NONFRACTION.finditer(doc):
        attrs = {k.lower(): v for k, v in _ATTR.findall(match.group(1))}
        context = contexts.get(attrs.get("contextref", ""))
        name = attrs.get("name", "")
        if context is None or not name:
            continue
        printed = _text(match.group(2))
        digits = printed.replace(",", "").replace("$", "").replace("(", "").replace(")", "").strip()
        try:
            value = Decimal(digits) * (Decimal(10) ** int(attrs.get("scale", "0") or 0))
        except (InvalidOperation, ValueError):
            continue  # dashes, text and other non-numbers
        if attrs.get("sign") == "-":
            value = -value
        facts.append(
            IxFact(name.split(":")[-1], value, context, printed, _row_text(doc, match.start()))
        )
    return facts


@dataclass(frozen=True)
class CrossCheck:
    status: str  # match | mismatch | not_in_document
    filing_value: Decimal | None
    row_text: str
    label_plausible: bool


def check_claim(
    facts: list[IxFact],
    concept: str,
    start: str | None,
    end: str,
    true_value: Decimal,
    metric: str,
) -> CrossCheck:
    candidates = [
        f
        for f in facts
        if f.concept == concept
        and not f.context.has_dimensions
        and f.context.end == end
        and f.context.start == start
    ]
    if not candidates:
        return CrossCheck("not_in_document", None, "", False)
    hit = next((f for f in candidates if abs(f.value) == abs(true_value)), None)
    chosen = hit or candidates[0]
    words = LABEL_WORDS.get(metric, ())
    plausible = any(w in chosen.row_text.lower() for w in words)
    return CrossCheck("match" if hit else "mismatch", chosen.value, chosen.row_text, plausible)


def filing_document(client: SecClient, cik: str, accession: str) -> str:
    folder = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}"
    index = client.get_json(f"{folder}/index.json")
    files = index.get("directory", {}).get("item", [])
    candidates = [
        f
        for f in files
        if str(f.get("name", "")).lower().endswith((".htm", ".html"))
        and not re.match(r"^(R\d+|Financial_Report|ex)", str(f["name"]), re.I)
    ]
    if not candidates:
        raise RuntimeError(f"no main document found for {accession}")
    biggest = max(candidates, key=lambda f: int(f.get("size") or 0))
    return client.get_text(f"{folder}/{biggest['name']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cross-check true values against filings")
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--bad", type=int, default=15)
    parser.add_argument("--clean", type=int, default=15)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--companies", type=Path, default=Path("bench/companies.json"))
    args = parser.parse_args(argv)

    records = [json.loads(line) for line in args.data.read_text("utf-8").splitlines() if line]
    ciks = {c["ticker"]: c["cik"] for c in json.loads(args.companies.read_text("utf-8"))}
    picked = sample_outputs(records, args.bad, args.clean, args.seed)
    client = SecClient.from_env(cache_dir="data/raw/sec")

    docs: dict[str, list[IxFact]] = {}
    rows: list[dict[str, Any]] = []
    for record in picked:
        for c in record["claims"]:
            ev = c["evidence"]
            acc = ev["accession"]
            if acc not in docs:
                docs[acc] = parse_ixbrl(filing_document(client, ciks[c["ticker"]], acc))
            result = check_claim(
                docs[acc],
                ev["concept"],
                ev["period_start"],
                ev["period_end"],
                Decimal(c["true_value"]),
                c["metric"],
            )
            rows.append(
                {
                    "claim": c["id"],
                    "ticker": c["ticker"],
                    "metric": c["metric"],
                    "fiscal_year": c["stated_year"],
                    "true_value": c["true_value"],
                    "filing_value": None
                    if result.filing_value is None
                    else str(result.filing_value),
                    "status": result.status,
                    "label_plausible": result.label_plausible,
                    "printed_row": result.row_text,
                    "accession": acc,
                }
            )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    n = len(rows)
    counts = {
        s: sum(r["status"] == s for r in rows) for s in ("match", "mismatch", "not_in_document")
    }
    plausible = sum(r["label_plausible"] for r in rows if r["status"] == "match")
    print(f"{n} claims in {len(docs)} filings: {counts}")
    print(f"printed row label looks right for {plausible} of {counts['match']} matched claims")
    for r in rows:
        if r["status"] != "match" or not r["label_plausible"]:
            print(
                f"  CHECK {r['claim']} {r['ticker']} {r['metric']} FY{r['fiscal_year']}: "
                f"{r['status']}; row: {r['printed_row'][:110]!r}"
            )
    print(f"saved {args.out} ({client.requests_made} SEC requests)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
