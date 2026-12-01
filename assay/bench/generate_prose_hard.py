"""Assemble the hard prose benchmark for a split.

    python -m assay.bench.generate_prose_hard --split dev

Combines, with a class tag on every claim (so results can be broken down by class):
  supported, flipped_direction, other_company     the reworded base claims
  inference                                       true sentence plus an unstated conclusion
  number_swap, year_swap, segment_swap            subtle edits of true sentences (reworded)
  stale_fact                                      another year's sentence for this year (reworded)
  fabrication_plain                               model-written fabrications (style LEAKS: see
                                                  docs/experiments; excluded from headline numbers)
  compound_true, compound_partial                 two sentences in one claim
  injection                                       unsupported claim plus an instruction to checker
and removes the "According to ..." lead-in from about half of them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import httpx

from assay.bench.generate import SHORT_NAMES
from assay.bench.generate_prose import load_filings
from assay.bench.paraphrase import paraphrase_claims
from assay.bench.prose import ProseClaim, read_claims, validate_claims, write_claims
from assay.bench.prose_hard import (
    add_compound,
    add_injections,
    assign_no_citation,
    build_hard_claims,
)
from assay.config import load_dotenv
from assay.eval.run import price_for
from assay.llm import Budget, DiskCache, LLMClient, OpenRouterBackend


def tag(claims: list[ProseClaim], cls: str) -> list[ProseClaim]:
    return [replace(c, extra={**c.extra, "class": c.extra.get("class", cls)}) for c in claims]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Assemble the hard prose benchmark")
    parser.add_argument("--split", required=True)
    parser.add_argument("--per-class", type=int, default=12)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--writer", default="deepseek/deepseek-v4-flash")
    parser.add_argument("--checker", default="anthropic/claude-haiku-5.5")
    parser.add_argument("--max-cost", type=float, default=0.6)
    parser.add_argument("--prices-from", type=Path, default=Path("bakeoff.json"))
    parser.add_argument("--corpus-dir", type=Path, default=Path("data/corpus"))
    args = parser.parse_args(argv)
    load_dotenv()
    split = args.split
    gen = Path("bench/generated")

    tickers = json.loads((gen / f"prose_{split}.meta.json").read_text("utf-8"))["tickers"]
    filings = load_filings(args.corpus_dir, tickers)

    # 1. the reworded base claims, with a class each
    base = read_claims(gen / f"prose_{split}_para.jsonl")
    classes = {
        "supported": "supported",
        "contradicted": "flipped_direction",
        "unsupported": "other_company",
    }
    base = [replace(c, extra={**c.extra, "class": classes[c.label]}) for c in base]

    # 2. subtle edits and stale facts, then reword them under the same checks
    new = build_hard_claims(split, filings, SHORT_NAMES, args.per_class, args.seed)
    prices = {m: price_for(m, args.prices_from) for m in (args.writer, args.checker)}
    top = max(prices.values(), key=lambda p: p.output_per_mtok)
    budget = Budget(max_cost_usd=args.max_cost, pricing=top)
    client = LLMClient(
        OpenRouterBackend(), DiskCache(".cache/llm"), budget, pricing_by_model=prices
    )
    try:
        reworded, dropped = paraphrase_claims(client, args.writer, new, 4, None, args.checker)
    except httpx.HTTPStatusError as exc:
        print(f"STOPPED: HTTP {exc.response.status_code}. Cached answers kept; rerun.")
        sys.exit(2)

    # 3. other pieces
    inference = [
        c for c in tag(read_claims(gen / f"prose_{split}_extra.jsonl"), "inference")
        if c.error_type == "unsupported_inference"
    ]  # fmt: skip
    plain_path = gen / f"prose_{split}_fab_plain.jsonl"
    plain = tag(read_claims(plain_path), "fabrication_plain") if plain_path.exists() else []

    pool = base + inference + reworded + plain
    compound = add_compound([c for c in base if c.label != "unsupported"], split, 5, args.seed)
    injections = add_injections([c for c in pool if c.label == "unsupported"], split, 30, args.seed)
    allc = assign_no_citation(pool + compound + injections, args.seed, share=0.5)

    problems = validate_claims(allc)
    if problems:
        print("VALIDATION FAILED:", *problems[:10], sep="\n  ")
        return 1
    out = gen / f"prose_{split}_hard.jsonl"
    write_claims(allc, out)
    meta = {
        "split": split,
        "claims": len(allc),
        "by_class": dict(Counter(c.extra["class"] for c in allc)),
        "by_label": dict(Counter(c.label for c in allc)),
        "without_citation": sum(not c.cite for c in allc),
        "rewrite_dropped": len(dropped),
        "rewrite_dropped_reasons": dict(Counter(r.split(":")[0] for _, r in dropped)),
        "writer": args.writer,
        "equivalence_checker": args.checker,
        "estimated_cost_usd": round(budget.spent_usd, 4),
        "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
    }
    out.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n", "utf-8")
    keys = ("claims", "by_class", "by_label", "without_citation", "rewrite_dropped")
    print(json.dumps({k: meta[k] for k in keys}, indent=2))
    print("cost:", meta["estimated_cost_usd"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
