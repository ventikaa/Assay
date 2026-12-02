"""Evaluate prose-claim checkers on the prose benchmark.

    python -m assay.eval.run_prose --split dev --method overlap
    python -m assay.eval.run_prose --split dev --method llm --model <id>

Ground truth per claim is supported / contradicted / unsupported. A checker answers
supported / contradicted / not_found. Reported:
  * retrieval: is the source passage among the top-k retrieved?
  * strict accuracy: supported->supported, contradicted->contradicted,
    unsupported->not_found (or contradicted)
  * bad-claim recall: claims that are NOT supported and are NOT passed as supported
  * false alarm rate: supported claims that are not passed
Intervals resample companies (outputs of one company are not independent).
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx

from assay.bench.generate import SHORT_NAMES
from assay.bench.generate_prose import load_filings
from assay.bench.prose import ProseClaim, read_claims
from assay.config import load_dotenv
from assay.core.types import Claim, ClaimType
from assay.eval.run import git_state, price_for
from assay.llm import Budget, DiskCache, LLMClient, OpenRouterBackend
from assay.verify.numeric import CompanyResolver
from assay.verify.textual import FilingTextSource, LLMJudgeVerifier, OverlapVerifier

LABELS = ("supported", "contradicted", "unsupported")
PREDS = ("supported", "contradicted", "not_found")


def to_claim(pc: ProseClaim) -> Claim:
    return Claim(
        id=pc.id,
        text=pc.text,
        type=ClaimType.TEXTUAL,
        entity=pc.company,
        period=f"fiscal {pc.fiscal_year}" if pc.cite else None,
    )


def auroc(positive_scores: list[float], negative_scores: list[float]) -> float | None:
    """Chance that a random supported claim scores higher than a random unsupported one.

    1.0 is perfect separation; 0.5 is no better than guessing. Ties count half.
    """
    if not positive_scores or not negative_scores:
        return None
    wins = 0.0
    for p in positive_scores:
        for n in negative_scores:
            wins += 1.0 if p > n else (0.5 if p == n else 0.0)
    return wins / (len(positive_scores) * len(negative_scores))


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def ratio(n: int, d: int) -> float | None:
        return n / d if d else None

    confusion = {g: dict.fromkeys(PREDS, 0) for g in LABELS}
    for r in rows:
        confusion[r["gt"]][r["pred"]] += 1
    bad = [r for r in rows if r["gt"] != "supported"]
    good = [r for r in rows if r["gt"] == "supported"]
    contra = [r for r in rows if r["gt"] == "contradicted"]
    unsup = [r for r in rows if r["gt"] == "unsupported"]
    # Contradiction precision is measured only where the truth about contradiction is
    # known: claims that are supported or were built by flipping a sentence. An
    # "unsupported" claim from another company can legitimately be contradicted by the
    # filing too, so such a call is counted separately, not as a mistake.
    known = [r for r in rows if r["gt"] in ("supported", "contradicted")]
    predicted_contra = [r for r in known if r["pred"] == "contradicted"]
    donor_called_contra = [r for r in unsup if r["pred"] == "contradicted"]
    binary_correct = sum((r["gt"] == "supported") == (r["pred"] == "supported") for r in rows)
    strict = sum(
        (r["gt"] == "supported" and r["pred"] == "supported")
        or (r["gt"] == "contradicted" and r["pred"] == "contradicted")
        or (r["gt"] == "unsupported" and r["pred"] in ("not_found", "contradicted"))
        for r in rows
    )
    retr = [r for r in rows if r["gold_rank"] is not None or r["gt"] != "unsupported"]
    retr = [r for r in retr if r["gt"] != "unsupported"]
    by_error_type: dict[str, dict[str, Any]] = {}
    for et in sorted({r["error_type"] for r in bad if r.get("error_type")}):
        group = [r for r in bad if r.get("error_type") == et]
        by_error_type[et] = {
            "n": len(group),
            "flagged": ratio(sum(r["pred"] != "supported" for r in group), len(group)),
            "called_contradicted": ratio(
                sum(r["pred"] == "contradicted" for r in group), len(group)
            ),
        }
    by_class: dict[str, dict[str, Any]] = {}
    for cls in sorted({str(r["cls"]) for r in rows if r.get("cls")}):
        group = [r for r in rows if r.get("cls") == cls]
        not_passed = sum(r["pred"] != "supported" for r in group)
        by_class[cls] = {
            "n": len(group),
            "gt": group[0]["gt"],
            "not_passed": ratio(not_passed, len(group)),
            "called_contradicted": ratio(
                sum(r["pred"] == "contradicted" for r in group), len(group)
            ),
        }
    scores = {r["score"] for r in rows if r.get("score") is not None}
    auroc_value = (
        auroc([r["score"] for r in good], [r["score"] for r in bad]) if len(scores) > 3 else None
    )
    return {
        "by_class": by_class,
        "by_error_type": by_error_type,
        "auroc_supported_vs_not": auroc_value,
        "claims": len(rows),
        "confusion": confusion,
        "strict_accuracy": ratio(strict, len(rows)),
        "binary_accuracy": ratio(binary_correct, len(rows)),
        "donor_called_contradicted": len(donor_called_contra),
        "bad_claim_recall": ratio(sum(r["pred"] != "supported" for r in bad), len(bad)),
        "false_alarm_rate": ratio(sum(r["pred"] != "supported" for r in good), len(good)),
        "contradicted_recall": ratio(sum(r["pred"] == "contradicted" for r in contra), len(contra)),
        "unsupported_flagged": ratio(sum(r["pred"] != "supported" for r in unsup), len(unsup)),
        "contradiction_precision": ratio(
            sum(r["gt"] == "contradicted" for r in predicted_contra), len(predicted_contra)
        ),
        "retrieval_recall": {
            f"@{k}": ratio(
                sum(r["gold_rank"] is not None and r["gold_rank"] < k for r in retr), len(retr)
            )
            for k in (1, 3, 5)
        },
    }


KEYS = (
    "strict_accuracy",
    "binary_accuracy",
    "bad_claim_recall",
    "false_alarm_rate",
    "contradicted_recall",
)


def bootstrap(
    rows: list[dict[str, Any]], n: int = 1000, seed: int = 0
) -> dict[str, list[float | None]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        groups[r["ticker"]].append(r)
    tickers = sorted(groups)
    rng = random.Random(seed)
    samples: dict[str, list[float]] = {k: [] for k in KEYS}
    for _ in range(n):
        drawn = [rng.choice(tickers) for _ in tickers]
        s = summarize([r for t in drawn for r in groups[t]])
        for k in KEYS:
            if s[k] is not None:
                samples[k].append(s[k])
    out: dict[str, list[float | None]] = {}
    for k, v in samples.items():
        v.sort()
        out[k] = (
            [v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]] if len(v) >= 20 else [None, None]
        )
    return out


def fmt(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1%}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate prose-claim checkers")
    parser.add_argument("--split", default="dev")
    parser.add_argument("--variant", choices=["original", "para", "hard"], default="original")
    parser.add_argument("--method", choices=["overlap", "llm", "hhem", "nli"], required=True)
    parser.add_argument("--extra", action="store_true", help="add fabricated and inference claims")
    parser.add_argument(
        "--decompose", action="store_true", help="check each sentence of a claim separately"
    )
    parser.add_argument("--judge-mode", choices=["strict", "reasoned"], default="strict")
    parser.add_argument("--model", default=None)
    parser.add_argument("--provider", default=None)
    parser.add_argument("--threshold", type=float, default=0.8, help="overlap baseline only")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--max-cost", type=float, default=1.0)
    parser.add_argument("--prices-from", type=Path, default=Path("bakeoff.json"))
    parser.add_argument("--out-dir", type=Path, default=Path("results/prose"))
    parser.add_argument("--corpus-dir", type=Path, default=Path("data/corpus"))
    parser.add_argument("--companies", type=Path, default=Path("bench/companies.json"))
    args = parser.parse_args(argv)
    load_dotenv()

    suffix_v = {"original": "", "para": "_para", "hard": "_hard"}[args.variant]
    data = Path(f"bench/generated/prose_{args.split}{suffix_v}.jsonl")
    claims = read_claims(data)
    if args.extra:
        claims += read_claims(Path(f"bench/generated/prose_{args.split}_extra.jsonl"))
    if args.limit:
        claims = claims[: args.limit]
    meta = json.loads(data.with_suffix(".meta.json").read_text("utf-8"))
    split_meta = json.loads(
        Path(f"bench/generated/prose_{args.split}.meta.json").read_text("utf-8")
    )
    filings = load_filings(args.corpus_dir, split_meta["tickers"])
    companies = json.loads(args.companies.read_text("utf-8"))
    resolver = CompanyResolver(
        {c["ticker"]: [c["name"], SHORT_NAMES.get(c["ticker"], c["ticker"])] for c in companies}
    )
    source = FilingTextSource(filings, resolver, k=args.k)

    budget = Budget(max_calls=10**9)
    if args.method == "llm":
        if not args.model:
            parser.error("--model is required for --method llm")
        pricing = price_for(args.model, args.prices_from)
        budget = Budget(max_cost_usd=args.max_cost, pricing=pricing)
        client = LLMClient(
            OpenRouterBackend(),
            DiskCache(".cache/llm"),
            budget,
            pricing_by_model={args.model: pricing},
        )
        verifier: Any = LLMJudgeVerifier(client, args.model, args.provider, args.judge_mode)
    elif args.method == "hhem":
        from assay.verify.local import HHEMVerifier

        verifier = HHEMVerifier(threshold=args.threshold)
    elif args.method == "nli":
        from assay.verify.local import NLIVerifier

        verifier = NLIVerifier(entail_threshold=args.threshold, contradict_threshold=args.threshold)
    else:
        verifier = OverlapVerifier(args.threshold)

    if args.decompose:
        from assay.verify.textual import DecomposingVerifier

        verifier = DecomposingVerifier(source, verifier)

    def run_one(pc: ProseClaim) -> dict[str, Any]:
        claim = to_claim(pc)
        evidence = source.retrieve(claim)
        finding = verifier.verify(claim, evidence)
        rank = next((i for i, e in enumerate(evidence) if e.id == pc.source_chunk_id), None)
        return {
            "id": pc.id,
            "ticker": pc.ticker,
            "gt": pc.label,
            "error_type": pc.error_type,
            "cls": pc.extra.get("class") or pc.label,
            "cite": pc.cite,
            "score": finding.score,
            "pred": finding.label.value,
            "gold_rank": rank,
            "evidence_ids": [e.id for e in evidence],
            "rationale": finding.rationale,
            "text": pc.text,
        }

    workers = 1 if args.method in ("hhem", "nli") else args.workers  # local models: one CPU
    started = time.perf_counter()
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            rows = list(pool.map(run_one, claims))
    except httpx.HTTPStatusError as exc:
        print(
            f"STOPPED: HTTP {exc.response.status_code}. Cached answers are kept; rerun to continue."
        )
        sys.exit(2)
    elapsed = time.perf_counter() - started

    summary = summarize(rows)
    ci = bootstrap(rows)
    label = f"llm_{args.model}" if args.method == "llm" else args.method
    payload: dict[str, Any] = {
        "settings": {
            "split": args.split,
            "variant": args.variant,
            "method": args.method,
            "model": args.model,
            "threshold": args.threshold if args.method != "llm" else None,
            "extra": args.extra,
            "decompose": args.decompose,
            "judge_mode": args.judge_mode,
            "k": args.k,
            "claims": len(rows),
            "data_sha256": meta["sha256"],
            "git": git_state(),
            "seconds": round(elapsed, 1),
            "estimated_cost_usd": round(budget.spent_usd, 4),
        },
        "summary": summary,
        "intervals_95_by_company": ci,
        "mistakes": [
            r
            for r in rows
            if (r["gt"] == "supported") != (r["pred"] == "supported")
            or (r["gt"] == "contradicted" and r["pred"] != "contradicted")
        ],
        "rows": rows,
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    suffix = f"_t{args.threshold}" if args.method != "llm" else ""
    if args.extra:
        suffix += "_extra"
    if args.decompose:
        suffix += "_parts"
    if args.method == "llm" and args.judge_mode != "strict":
        suffix += f"_{args.judge_mode}"
    path = args.out_dir / f"{args.split}{suffix_v}_{label.replace('/', '_')}{suffix}.json"
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"{args.split}{suffix_v} prose: {len(rows)} claims | {label}")
    print("             pred: supported  contradicted  not_found")
    for g in LABELS:
        c = summary["confusion"][g]
        print(f"  {g:13s}      {c['supported']:6d}  {c['contradicted']:11d}  {c['not_found']:9d}")

    def line(k: str) -> str:
        lo, hi = ci[k]
        rng = "" if lo is None or hi is None else f"  (95% CI {fmt(lo)} to {fmt(hi)})"
        return f"{fmt(summary[k])}{rng}"

    print(f"binary accuracy      {line('binary_accuracy')}   (supported vs not supported)")
    print(f"strict accuracy      {line('strict_accuracy')}")
    print(f"bad-claim recall     {line('bad_claim_recall')}   (non-supported claims not passed)")
    print(
        f"false alarm rate     {line('false_alarm_rate')}   (supported claims that are not passed)"
    )
    flagged = fmt(summary["unsupported_flagged"])
    print(f"contradicted recall  {line('contradicted_recall')}   unsupp. flagged {flagged}")
    print(
        f"contradiction precision {fmt(summary['contradiction_precision'])} "
        f"(supported/flipped claims only); other-company claims called contradicted: "
        f"{summary['donor_called_contradicted']}"
    )
    if summary["auroc_supported_vs_not"] is not None:
        print(f"AUROC (supported vs not) {summary['auroc_supported_vs_not']:.3f}")
    for et, v in summary["by_error_type"].items():
        flagged, contra = fmt(v["flagged"]), fmt(v["called_contradicted"])
        print(f"  {et:22s} n={v['n']:3d}  flagged {flagged}  called contradicted {contra}")
    r = summary["retrieval_recall"]
    print(f"retrieval recall     top-1 {fmt(r['@1'])}, top-3 {fmt(r['@3'])}, top-5 {fmt(r['@5'])}")
    cfg = payload["settings"]
    print(f"cost ~${cfg['estimated_cost_usd']}, {cfg['seconds']}s | saved {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
