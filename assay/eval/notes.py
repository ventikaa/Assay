"""Run the production validator over a file of model-written notes and save every finding.

    python -m assay.eval.notes --notes NOTES.jsonl --out results/x.json

No answer key: this reports what was decided. A person (or, labelled as such, a proxy judge)
has to say whether the decisions were right.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from assay.bench.generate import SHORT_NAMES
from assay.build import EXTRACTOR, JUDGE, build_validator
from assay.config import load_dotenv
from assay.eval.real_outputs import make_client


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a file of notes")
    parser.add_argument("--notes", type=Path, required=True, nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--max-cost", type=float, default=1.0)
    args = parser.parse_args(argv)
    load_dotenv()
    notes = [
        json.loads(line) for path in args.notes for line in path.read_text("utf-8").splitlines()
    ]
    tickers = sorted({n["ticker"] for n in notes})
    client = make_client([EXTRACTOR, JUDGE], args.max_cost)
    validator = build_validator(client, tickers)

    def one(note: dict[str, Any]) -> dict[str, Any]:
        out = validator.validate(
            note["id"], note["text"], company=SHORT_NAMES[note["ticker"]], fiscal_year=note["year"]
        )
        claims = {c.id: c for c in out.numeric.claims}
        figures = [
            {
                "claim": claims[f.claim_id].text if f.claim_id in claims else "",
                "amount": claims[f.claim_id].source_cue if f.claim_id in claims else None,
                "label": f.label.value,
                "verifier": f.verifier,
                "why": f.rationale,
                "resolved_by_text": f.claim_id in out.resolved,
            }
            for f in out.numeric.findings
        ]
        prose = [
            {"sentence": s, "label": f.label.value, "why": f.rationale}
            for s, f in zip(out.sentences, out.prose, strict=True)
        ]
        return {
            "note": note["id"],
            "writer": note["writer"],
            "ticker": note["ticker"],
            "verdict": out.verdict.decision.value,
            "figures": figures,
            "prose": prose,
            "settled_sentences": out.skipped_sentences,
        }

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(one, notes))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    figures = [f for r in results for f in r["figures"]]
    prose = [p for r in results for p in r["prose"]]
    print(f"{len(results)} notes: {dict(Counter(r['verdict'] for r in results))}")
    print(f"figure findings: {dict(Counter(f['label'] for f in figures))}")
    print(f"sentences read against the filing: {dict(Counter(p['label'] for p in prose))}")
    print(f"sentences settled by exact figures: {sum(r['settled_sentences'] for r in results)}")
    print(f"cost ~${client.budget.spent_usd:.4f} | saved {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
