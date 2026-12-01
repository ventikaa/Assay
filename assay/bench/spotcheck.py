"""Hand-check sheet: lets a person verify the generator's labels against filings.

For a sample of generated outputs it writes a markdown checklist: the text, each
claim, the label the generator gave it, the trusted true value, and a link to the
SEC filing it came from. A person opens the filing and ticks each box.

The share of boxes that fail is the generator's measured label error rate, and goes
in docs/DATA_NOTES.md. This is what makes the benchmark's ground truth trustworthy.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any


def filing_url(cik: str, accession: str | None) -> str:
    if not accession:
        return "(no accession recorded)"
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/"


def sample_outputs(
    records: list[dict[str, Any]], n_bad: int, n_clean: int, seed: int
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    bad = [r for r in records if r["has_error"]]
    clean = [r for r in records if not r["has_error"]]
    picked = rng.sample(bad, min(n_bad, len(bad))) + rng.sample(clean, min(n_clean, len(clean)))
    rng.shuffle(picked)
    return picked


def render_sheet(records: list[dict[str, Any]], ciks: dict[str, str], title: str) -> str:
    lines = [
        f"# {title}",
        "",
        "For each claim: open the filing link, find the metric for the fiscal year, and tick the",
        "boxes. Two checks per claim:",
        "1. **True value**: does the 'true value' match the filing?",
        "2. **Label**: is the label right? (stated number inside the rounding interval of the",
        "   true value = correct; outside = incorrect)",
        "",
        "Write any disagreement under the claim. Count failures at the end.",
        "",
    ]
    for r in records:
        lines += [
            f"## {r['id']}  ({'has error' if r['has_error'] else 'clean'})",
            "",
            r["text"],
            "",
        ]
        for c in r["claims"]:
            ev = c["evidence"]
            lines += [
                f"- **{c['id']}** `{c['metric']}`, {c['company']}, fiscal {c['stated_year']}",
                f"  - sentence: {c['sentence']}",
                f"  - stated: {c['text_value']} (means {c['stated_value']}, "
                f"rounding unit {c['rounding_unit']})",
                f"  - true value: {c['true_value']}  | concept `{ev.get('concept')}`, "
                f"period ends {ev.get('period_end')}",
                f"  - filing: {filing_url(ciks[c['ticker']], ev.get('accession'))}",
                f"  - generator label: **{c['label']}**"
                + (f" ({c['error_type']} via {c['operator']})" if c["error_type"] else "")
                + (f", number really from: {c['value_source']}" if c.get("value_source") else ""),
                "  - [ ] true value matches the filing    - [ ] label is right",
                "",
            ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write a hand-check sheet")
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
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        render_sheet(picked, ciks, f"Hand-check sheet: {args.data.name}") + "\n", "utf-8"
    )
    print(
        f"wrote {args.out}: {len(picked)} outputs, {sum(len(r['claims']) for r in picked)} claims"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
