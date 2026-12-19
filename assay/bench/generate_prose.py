"""Generate the prose-claim benchmark for a split.

python -m assay.bench.generate_prose --split dev --per-class 30 --seed 7
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from assay.bench.generate import SHORT_NAMES
from assay.bench.prose import build_prose_claims, validate_claims, write_claims
from assay.corpus.filings import Chunk, read_chunks


def load_filings(
    corpus_dir: Path, tickers: list[str]
) -> dict[tuple[str, str], tuple[int, list[Chunk]]]:
    filings: dict[tuple[str, str], tuple[int, list[Chunk]]] = {}
    for ticker in tickers:
        grouped: dict[str, list[Chunk]] = defaultdict(list)
        for chunk in read_chunks(corpus_dir / f"{ticker}.jsonl"):
            grouped[chunk.accession].append(chunk)
        for accession, chunks in grouped.items():
            filings[(ticker, accession)] = (chunks[0].fiscal_year, chunks)
    return filings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate prose claims")
    parser.add_argument(
        "--split", required=True, choices=["dev", "calibration", "test", "stress", "fresh"]
    )
    parser.add_argument("--per-class", type=int, default=30)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--corpus-dir", type=Path, default=Path("data/corpus"))
    parser.add_argument("--splits-file", type=Path, default=Path("bench/splits.json"))
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    tickers = json.loads(args.splits_file.read_text("utf-8"))[args.split]
    filings = load_filings(args.corpus_dir, tickers)
    claims = build_prose_claims(args.split, filings, SHORT_NAMES, args.per_class, args.seed)
    problems = validate_claims(claims)
    if problems:
        print("VALIDATION FAILED:", *problems[:10], sep="\n  ")
        return 1
    out = args.out or Path(f"bench/generated/prose_{args.split}.jsonl")
    write_claims(claims, out)
    text = out.read_text("utf-8")
    meta = {
        "split": args.split,
        "seed": args.seed,
        "per_class_requested": args.per_class,
        "tickers": tickers,
        "filings": sorted(f"{t}:{a}" for t, a in filings),
        "claims": len(claims),
        "by_label": dict(Counter(c.label for c in claims)),
        "by_company_label": {
            t: dict(Counter(c.label for c in claims if c.ticker == t)) for t in tickers
        },
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }
    out.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n", "utf-8")
    print(json.dumps({k: meta[k] for k in ("claims", "by_label", "by_company_label")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
