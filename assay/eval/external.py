"""Run the checkers on published benchmarks that I did not build.

Two open datasets (both CC-BY-SA 3.0, downloaded at run time into the git-ignored
`data/external/`, never committed):

  VitaminC   a claim and ONE Wikipedia sentence of evidence; the claim is supported,
             refuted, or there is not enough information. Claims come in contrast pairs
             that differ by a minimal edit, which is the weakness the synthetic edits probe.
  WikiBio    sentences a language model wrote about real people, each labelled by a person
             as accurate, minor_inaccurate or major_inaccurate against the person's
             Wikipedia paragraph (the SelfCheckGPT dataset). These are real model errors.

Settings (thresholds, prompt) are the ones fixed on my own dev data BEFORE running this, so
it is an out-of-sample check and not another round of tuning. Threshold-free AUROC is
reported as well, so a poor threshold cannot hide a good score or flatter a bad one.

    python -m assay.eval.external --dataset vitaminc --method nli
"""

from __future__ import annotations

import argparse
import ast
import json
import random
import time
from collections import Counter
from pathlib import Path
from typing import Any

import httpx

from assay.config import load_dotenv
from assay.core.types import Claim, ClaimType, Evidence, FindingLabel
from assay.eval.run import git_state, price_for
from assay.eval.run_prose import auroc

ROWS_API = "https://datasets-server.huggingface.co/rows"
DATA_DIR = Path("data/external")


def fetch_rows(dataset: str, split: str, offset: int, length: int = 100) -> list[dict[str, Any]]:
    for attempt in range(4):
        response = httpx.get(
            ROWS_API,
            params={"dataset": dataset, "config": "default", "split": split,
                    "offset": offset, "length": length},
            timeout=60,
        )  # fmt: skip
        if response.status_code == 200:
            return [r["row"] for r in response.json()["rows"]]
        time.sleep(1.5 * (attempt + 1))
    response.raise_for_status()
    return []


def load_vitaminc(per_label: int = 200, seed: int = 7) -> list[dict[str, Any]]:
    path = DATA_DIR / f"vitaminc_test_{per_label}_{seed}.jsonl"
    if path.exists():
        return [json.loads(line) for line in path.read_text("utf-8").splitlines()]
    rng = random.Random(seed)
    total = 55197
    pool: list[dict[str, Any]] = []
    for offset in rng.sample(range(0, total - 100, 100), 24):
        pool += fetch_rows("tals/vitaminc", "test", offset)
        time.sleep(0.3)
    by_label: dict[str, list[dict[str, Any]]] = {}
    for row in pool:
        by_label.setdefault(row["label"], []).append(row)
    sample: list[dict[str, Any]] = []
    for label in ("SUPPORTS", "REFUTES", "NOT ENOUGH INFO"):
        rows = by_label.get(label, [])
        rng.shuffle(rows)
        sample += rows[:per_label]
    keep = ("unique_id", "label", "claim", "evidence")
    sample = [{k: r[k] for k in keep} for r in sample]
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in sample) + "\n", encoding="utf-8")
    return sample


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else ast.literal_eval(value)


def load_wikibio() -> list[dict[str, Any]]:
    path = DATA_DIR / "wikibio_gpt3.jsonl"
    if path.exists():
        return [json.loads(line) for line in path.read_text("utf-8").splitlines()]
    rows: list[dict[str, Any]] = []
    for offset in range(0, 238, 100):
        rows += fetch_rows("potsawee/wiki_bio_gpt3_hallucination", "evaluation", offset)
        time.sleep(0.3)
    keep = [
        {
            "idx": r["wiki_bio_test_idx"],
            "wiki": r["wiki_bio_text"],
            "sentences": _as_list(r["gpt3_sentences"]),
            "annotation": _as_list(r["annotation"]),
        }
        for r in rows
    ]
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in keep) + "\n", encoding="utf-8")
    return keep


def as_claim(text: str, i: str) -> Claim:
    # "Claim: " is the lead-in the checkers strip, so the sentence itself is left intact
    return Claim(id=i, text=f"Claim: {text}", type=ClaimType.TEXTUAL, entity="x", period=None)


def average_precision(scores: list[float], positives: list[bool]) -> float | None:
    """Area under the precision-recall curve; higher score should mean 'positive'."""
    pairs = sorted(zip(scores, positives, strict=True), key=lambda p: -p[0])
    total = sum(positives)
    if not total:
        return None
    hits, area = 0, 0.0
    for rank, (_, is_pos) in enumerate(pairs, start=1):
        if is_pos:
            hits += 1
            area += hits / rank
    return area / total


def vitaminc_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    names = {"SUPPORTS": FindingLabel.SUPPORTED, "REFUTES": FindingLabel.CONTRADICTED,
             "NOT ENOUGH INFO": FindingLabel.NOT_FOUND}  # fmt: skip
    three = sum(names[r["gt"]].value == r["pred"] for r in rows)
    supported = [r for r in rows if r["gt"] == "SUPPORTS"]
    other = [r for r in rows if r["gt"] != "SUPPORTS"]
    binary = sum((r["gt"] == "SUPPORTS") == (r["pred"] == "supported") for r in rows)
    per_label = {
        label: sum(names[label].value == r["pred"] for r in rows if r["gt"] == label)
        / max(1, sum(r["gt"] == label for r in rows))
        for label in names
    }
    return {
        "claims": len(rows),
        "three_way_accuracy": three / len(rows),
        "binary_accuracy_supported_vs_not": binary / len(rows),
        "recall_by_label": per_label,
        "auroc_supported_vs_not": auroc(
            [r["score"] for r in supported], [r["score"] for r in other]
        ),
        "pred_counts": dict(Counter(r["pred"] for r in rows)),
    }


def wikibio_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def block(positive_labels: set[str]) -> dict[str, Any]:
        pos = [r["annotation"] in positive_labels for r in rows]
        risk = [1.0 - r["score"] for r in rows]
        flagged = [r["pred"] != "supported" for r in rows]
        tp = sum(f and p for f, p in zip(flagged, pos, strict=True))
        pos_n, flag_n = sum(pos), sum(flagged)
        return {
            "positives": pos_n,
            "base_rate": pos_n / len(rows),
            "auc_pr": average_precision(risk, pos),
            "auroc": auroc(
                [x for x, p in zip(risk, pos, strict=True) if p],
                [x for x, p in zip(risk, pos, strict=True) if not p],
            ),
            "precision": tp / flag_n if flag_n else None,
            "recall": tp / pos_n if pos_n else None,
        }

    return {
        "sentences": len(rows),
        "labels": dict(Counter(r["annotation"] for r in rows)),
        "major_vs_rest": block({"major_inaccurate"}),
        "any_inaccuracy_vs_accurate": block({"major_inaccurate", "minor_inaccurate"}),
    }


def make_verifier(args: argparse.Namespace) -> Any:
    if args.method == "hhem":
        from assay.verify.local import HHEMVerifier

        return HHEMVerifier(threshold=args.threshold)
    if args.method == "nli":
        from assay.verify.local import NLIVerifier

        return NLIVerifier(entail_threshold=args.threshold, contradict_threshold=args.threshold)
    from assay.llm import Budget, DiskCache, LLMClient, OpenRouterBackend
    from assay.verify.textual import LLMJudgeVerifier

    pricing = price_for(args.model, Path("bakeoff.json"))
    client = LLMClient(
        OpenRouterBackend(), DiskCache(".cache/llm"),
        Budget(max_cost_usd=args.max_cost, pricing=pricing), pricing_by_model={args.model: pricing},
    )  # fmt: skip
    return LLMJudgeVerifier(client, args.model, mode=args.judge_mode)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate on outside benchmarks")
    parser.add_argument("--dataset", choices=["vitaminc", "wikibio"], required=True)
    parser.add_argument("--method", choices=["hhem", "nli", "llm"], required=True)
    parser.add_argument("--threshold", type=float, default=None)
    parser.add_argument("--model", default="anthropic/claude-haiku-5.5")
    parser.add_argument("--judge-mode", choices=["strict", "reasoned"], default="strict")
    parser.add_argument("--per-label", type=int, default=200)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--max-cost", type=float, default=1.0)
    parser.add_argument("--out-dir", type=Path, default=Path("results/external"))
    args = parser.parse_args(argv)
    load_dotenv()
    if args.threshold is None:  # the values fixed on dev before this run
        args.threshold = {"hhem": 0.7, "nli": 0.8}.get(args.method, 0.0)
    verifier = make_verifier(args)

    items: list[dict[str, Any]] = []
    if args.dataset == "vitaminc":
        for r in load_vitaminc(args.per_label)[: args.limit]:
            items.append({"id": r["unique_id"], "gt": r["label"], "claim": r["claim"],
                          "evidence": r["evidence"]})  # fmt: skip
    else:
        for p in load_wikibio():
            for k, (sentence, label) in enumerate(
                zip(p["sentences"], p["annotation"], strict=True)
            ):
                items.append({"id": f"{p['idx']}-{k}", "annotation": label, "claim": sentence,
                              "evidence": p["wiki"]})  # fmt: skip
        items = items[: args.limit]

    workers = 1 if args.method != "llm" else args.workers

    def run_one(item: dict[str, Any]) -> dict[str, Any]:
        claim = as_claim(item["claim"], item["id"])
        evidence = [Evidence(id="e0", kind="text", content=item["evidence"])]
        finding = verifier.verify(claim, evidence)
        # the claim and evidence text belong to the outside dataset (CC-BY-SA), so saved results
        # keep only the id, the label and our prediction; the text is re-readable from the cache
        return {**{k: v for k, v in item.items() if k not in ("evidence", "claim")},
                "pred": finding.label.value, "score": finding.score}  # fmt: skip

    from concurrent.futures import ThreadPoolExecutor

    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(run_one, items))
    summary = vitaminc_metrics(rows) if args.dataset == "vitaminc" else wikibio_metrics(rows)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    tag = args.method if args.method != "llm" else f"llm_{args.model.replace('/', '_')}"
    if args.method == "llm" and args.judge_mode != "strict":
        tag += f"_{args.judge_mode}"
    path = args.out_dir / f"{args.dataset}_{tag}.json"
    path.write_text(json.dumps({
        "settings": {"dataset": args.dataset, "method": args.method, "threshold": args.threshold,
                     "model": args.model if args.method == "llm" else None, "git": git_state(),
                     "seconds": round(time.perf_counter() - started, 1)},
        "summary": summary, "rows": rows}, indent=2) + "\n", encoding="utf-8")  # fmt: skip
    print(f"{args.dataset} | {tag} | threshold {args.threshold}")
    print(json.dumps(summary, indent=2))
    print(f"saved {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
