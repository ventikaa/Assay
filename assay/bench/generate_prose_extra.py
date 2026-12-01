"""Generate fabricated-fact and unsupported-inference claims for a split.

python -m assay.bench.generate_prose_extra --split dev --per-type 12
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import httpx

from assay.bench.generate import SHORT_NAMES
from assay.bench.generate_prose import load_filings
from assay.bench.prose import candidates, validate_claims, write_claims
from assay.bench.prose_llm import FilingText, build_extra_claims
from assay.config import load_dotenv
from assay.eval.run import price_for
from assay.llm import Budget, DiskCache, LLMClient, OpenRouterBackend


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate fabricated and inference claims")
    parser.add_argument("--split", required=True)
    parser.add_argument("--per-type", type=int, default=12)
    parser.add_argument("--only", choices=["both", "fabricated"], default="both")
    parser.add_argument("--style", choices=["flowery", "plain"], default="flowery")
    parser.add_argument("--model", default="google/gemini-3.1-flash-lite")
    parser.add_argument("--provider", default=None)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--max-cost", type=float, default=0.5)
    parser.add_argument("--prices-from", type=Path, default=Path("bakeoff.json"))
    parser.add_argument("--corpus-dir", type=Path, default=Path("data/corpus"))
    parser.add_argument("--splits-file", type=Path, default=Path("bench/splits.json"))
    args = parser.parse_args(argv)
    load_dotenv()

    tickers = json.loads(args.splits_file.read_text("utf-8"))[args.split]
    loaded = load_filings(args.corpus_dir, tickers)
    filings = [
        FilingText(SHORT_NAMES[t], year, t, acc, chunks)
        for (t, acc), (year, chunks) in sorted(loaded.items())
    ]
    cands = {
        acc: [(c.sentence, c.chunk_id) for c in candidates(chunks)]
        for (_t, acc), (_y, chunks) in loaded.items()
    }
    pricing = price_for(args.model, args.prices_from)
    budget = Budget(max_cost_usd=args.max_cost, pricing=pricing)
    client = LLMClient(
        OpenRouterBackend(), DiskCache(".cache/llm"), budget, pricing_by_model={args.model: pricing}
    )
    try:
        claims, dropped = build_extra_claims(
            client, args.model, args.split, filings, cands, args.per_type, args.seed,
            progress=print, provider=args.provider,
            kinds=("fabricated",) if args.only == "fabricated" else ("fabricated", "inference"),
            plain=args.style == "plain",
        )  # fmt: skip
    except httpx.HTTPStatusError as exc:
        print(f"STOPPED: HTTP {exc.response.status_code}. Cached answers are kept; rerun.")
        sys.exit(2)
    problems = validate_claims(claims)
    if problems:
        print("VALIDATION FAILED:", *problems[:10], sep="\n  ")
        return 1
    name = "fab_plain" if args.style == "plain" else "extra"
    out = Path(f"bench/generated/prose_{args.split}_{name}.jsonl")
    write_claims(claims, out)
    meta = {
        "split": args.split,
        "generator_model": args.model,
        "claims": len(claims),
        "by_error_type": dict(Counter(c.error_type for c in claims)),
        "dropped_by_checks": dropped,
        "estimated_cost_usd": round(budget.spent_usd, 4),
        "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
    }
    out.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
