"""Run the validator on a generated split and score it.

    python -m assay.eval.run --data bench/generated/dev.jsonl --model <id> --limit 20

Every run writes a results file with the settings, the scores, 95% intervals that
resample companies, per-company scores and the list of mistakes, so any number in
a report can be traced to a file.

Splits: dev is for tuning and bake-offs. Running on calibration or test is allowed
but is logged in `results/` too; test must be run once, at the end (decision 0002).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx

from assay.bench import ALIAS_TABLE_VERSION, alias_table_fingerprint
from assay.bench.generate import SHORT_NAMES, FactIndex, build_index
from assay.config import load_dotenv
from assay.eval.metrics import (
    ClaimResult,
    OutputResult,
    bootstrap_by_company,
    per_company,
    summarize,
)
from assay.evidence.xbrl import FactStore
from assay.extract.extractor import LLMExtractor
from assay.llm import Budget, DiskCache, LLMClient, OpenRouterBackend, Pricing
from assay.pipeline import Pipeline, Report
from assay.policy.rules import RulePolicy
from assay.verify.consistency import ConsistencyChecker
from assay.verify.numeric import CompanyResolver, FactBookSource, NumericVerifier
from assay.verify.periods import resolve_period
from assay.verify.scope import ScopeCheck, ScopedNumericVerifier


def _gt_amount_span(gt: dict[str, Any]) -> tuple[int, int]:
    """Where the amount sits in the whole paragraph (the claim's most precise location)."""
    offset = gt["sentence"].find(gt["text_value"])
    start = gt["span_start"] + max(offset, 0)
    return start, start + len(gt["text_value"])


def _extracted_amount_span(claim: Any) -> tuple[int, int] | None:
    if claim.span is None or not claim.source_cue:
        return None
    offset = claim.text.find(claim.source_cue)
    if offset < 0:
        return None
    start = claim.span.start + offset
    return start, start + len(claim.source_cue)


def match_and_score(
    record: dict[str, Any], report: Report, resolver: CompanyResolver, index: FactIndex
) -> OutputResult:
    """Pair each ground-truth claim with the extracted claim at the same amount position.

    Matching by the amount's position (not the sentence) lets two figures in one
    sentence be told apart; ties between claims at the same spot go to the one whose
    metric agrees.
    """
    by_claim_id: dict[str, list[Any]] = {}
    for f in report.findings:
        by_claim_id.setdefault(f.claim_id, []).append(f)
    used: set[str] = set()
    claim_results: list[ClaimResult] = []
    for gt in record["claims"]:
        g_start, g_end = _gt_amount_span(gt)
        length = max(1, g_end - g_start)
        scored: list[tuple[float, bool, Any]] = []
        for ex in report.claims:
            span = _extracted_amount_span(ex)
            if ex.id in used or span is None:
                continue
            overlap = max(0, min(g_end, span[1]) - max(g_start, span[0])) / length
            if overlap >= 0.5:
                scored.append((overlap, ex.metric == gt["metric"], ex))
        best = max(scored, key=lambda t: (t[0], t[1]))[2] if scored else None
        result = ClaimResult(
            gt_id=gt["id"],
            operator=gt["operator"],
            error_type=gt["error_type"],
            gt_incorrect=gt["label"] == "incorrect",
            matched=best is not None,
        )
        if best is not None:
            used.add(best.id)
            found = by_claim_id.get(best.id, [])
            # A claim can have a filing-based finding and a consistency finding. The
            # filing-based one decides the claim's own verdict. The consistency check flags
            # BOTH sides of a conflicting pair (it cannot tell which is wrong), so its
            # flag must not make the correct side count as a false alarm; it is only
            # used when no filing-based finding exists, and is recorded separately.
            filing_based = [f for f in found if f.verifier != "consistency"]
            finding = filing_based[0] if filing_based else (found[0] if found else None)
            result.consistency_flag = any(f.verifier == "consistency" for f in found)
            ticker = resolver.resolve(best.entity)
            result.metric_ok = best.metric == gt["metric"]
            result.company_ok = ticker == gt["ticker"]
            result.year_ok = (
                ticker is not None
                and resolve_period(best.period, ticker, index) == gt["stated_year"]
            )
            result.value_ok = best.value == Decimal(gt["stated_value"])
            result.finding = finding.label.value if finding else None
            result.diagnosed = str(finding.error_type) if finding and finding.error_type else None
        claim_results.append(result)
    return OutputResult(
        output_id=record["id"],
        ticker=record["ticker"],
        has_error=record["has_error"],
        verdict=report.verdict.decision.value,
        claims=claim_results,
        n_extracted=len(report.claims),
        issues=len(report.issues),
        input_tokens=report.input_tokens,
        output_tokens=report.output_tokens,
        features=list(record.get("features", [])),
    )


def mistakes(results: list[OutputResult]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for r in results:
        for c in r.claims:
            missed = c.gt_incorrect and c.finding != "contradicted"
            false_alarm = (not c.gt_incorrect) and c.finding == "contradicted"
            unmatched = not c.matched
            if missed or false_alarm or unmatched:
                kind = "unmatched" if unmatched else ("missed" if missed else "false_alarm")
                out.append(
                    {
                        "output": r.output_id,
                        "claim": c.gt_id,
                        "kind": kind,
                        "operator": c.operator,
                        "finding": c.finding,
                        "metric_ok": c.metric_ok,
                        "year_ok": c.year_ok,
                        "company_ok": c.company_ok,
                        "value_ok": c.value_ok,
                    }
                )
    return out


def git_state() -> dict[str, Any]:
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
        dirty = bool(
            subprocess.run(
                ["git", "status", "--porcelain"], capture_output=True, text=True, check=True
            ).stdout.strip()
        )
        return {"commit": commit, "dirty": dirty}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "dirty": None}


def price_for(model: str, config: Path) -> Pricing:
    for item in json.loads(config.read_text(encoding="utf-8"))["candidates"]:
        if item["model"] == model:
            return Pricing(item["price_in"], item["price_out"])
    raise SystemExit(f"no price known for {model}; add it to {config}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate Assay on a generated split")
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--provider", default=None)
    parser.add_argument(
        "--scope-model", default=None, help="ask what kind of figure before calling it wrong"
    )
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--max-cost", type=float, default=1.0)
    parser.add_argument("--prices-from", type=Path, default=Path("bakeoff.json"))
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--out-dir", type=Path, default=Path("results"))
    parser.add_argument("--db", type=Path, default=Path("data/facts.sqlite"))
    parser.add_argument("--companies", type=Path, default=Path("bench/companies.json"))
    args = parser.parse_args(argv)
    load_dotenv()

    records = [json.loads(line) for line in args.data.read_text("utf-8").splitlines() if line]
    if args.limit:
        records = records[: args.limit]
    split = records[0]["split"]
    tickers = sorted({r["ticker"] for r in records})

    companies = json.loads(args.companies.read_text(encoding="utf-8"))
    ciks = {c["ticker"]: c["cik"] for c in companies}
    names = {c["ticker"]: [c["name"], SHORT_NAMES.get(c["ticker"], c["ticker"])] for c in companies}
    split_tickers = json.loads(args.data.with_suffix(".meta.json").read_text("utf-8"))["tickers"]
    store = FactStore(args.db)
    index = build_index(store, ciks, split_tickers)
    resolver = CompanyResolver(names)

    pricing = price_for(args.model, args.prices_from)
    budget = Budget(max_cost_usd=args.max_cost, pricing=pricing)
    prices = {args.model: pricing}
    if args.scope_model:
        prices[args.scope_model] = price_for(args.scope_model, args.prices_from)
    client = LLMClient(
        OpenRouterBackend(),
        DiskCache(".cache/llm"),
        budget,
        offline=args.offline,
        pricing_by_model=prices,
    )
    scope = ScopeCheck(client, args.scope_model) if args.scope_model else None
    pipeline = Pipeline(
        LLMExtractor(client, args.model, args.provider),
        FactBookSource(index, resolver),
        ScopedNumericVerifier(NumericVerifier(), scope) if scope else NumericVerifier(),
        RulePolicy(),
        consistency=ConsistencyChecker(resolver, index),
        scope=scope,
    )

    started = time.perf_counter()

    def run_one(record: dict[str, Any]) -> OutputResult:
        report = pipeline.validate(record["id"], record["text"])
        return match_and_score(record, report, resolver, index)

    try:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(run_one, records))
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        hint = {
            401: "the API key was rejected: check OPENROUTER_API_KEY in .env",
            402: "the account is out of credits: add credits in the OpenRouter dashboard",
            403: "the request was refused: check the key's limits and the model's access",
            429: "rate limited: wait a minute, or lower --workers",
        }.get(status, "an HTTP error from the model provider")
        print(f"STOPPED: HTTP {status}: {hint}.")
        print("Answers already received are cached, so rerunning continues where this stopped.")
        sys.exit(2)
    elapsed = time.perf_counter() - started

    summary = summarize(results)
    intervals = bootstrap_by_company(results)
    payload: dict[str, Any] = {
        "settings": {
            "data": str(args.data),
            "data_sha256": json.loads(args.data.with_suffix(".meta.json").read_text("utf-8"))[
                "sha256"
            ],
            "split": split,
            "outputs_run": len(records),
            "extractor_model": args.model,
            "scope_model": args.scope_model,
            "provider": args.provider,
            "alias_table_version": ALIAS_TABLE_VERSION,
            "alias_table_fingerprint": alias_table_fingerprint(),
            "policy": RulePolicy.version,
            "git": git_state(),
            "seconds": round(elapsed, 1),
            "estimated_cost_usd": round(budget.spent_usd, 4),
            "model_calls_made": budget.calls,
            "tickers": tickers,
        },
        "summary": summary,
        "intervals_95_by_company": {k: list(v) for k, v in intervals.items()},
        "per_company": per_company(results),
        "mistakes": mistakes(results),
        "results": [asdict(r) for r in results],
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    slug = args.model.replace("/", "_")
    out_path = args.out_dir / f"{split}_{slug}_{len(records)}.json"
    out_path.write_text(json.dumps(payload, indent=2, default=str) + "\n", encoding="utf-8")
    print_report(summary, intervals, payload["settings"], out_path)
    store.close()
    return 0


def fmt(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1%}"


def print_report(
    summary: dict[str, Any],
    intervals: dict[str, tuple[float | None, float | None]],
    settings: dict[str, Any],
    path: Path,
) -> None:
    e, d, o = summary["extraction"], summary["claim_detection"], summary["output_level"]

    def ci(name: str) -> str:
        lo, hi = intervals.get(name, (None, None))
        return "" if lo is None or hi is None else f"  (95% CI {fmt(lo)} to {fmt(hi)})"

    print(
        f"\n{settings['split']}: {summary['outputs']} outputs, {summary['claims']} claims, "
        f"{summary['incorrect_claims']} incorrect | model {settings['extractor_model']}"
    )
    print(f"extraction  span recall {fmt(e['span_recall'])}{ci('span_recall')}")
    print(
        f"            metric {fmt(e['metric_accuracy'])}, year {fmt(e['year_accuracy'])}, "
        f"company {fmt(e['company_accuracy'])}, value {fmt(e['value_accuracy'])}"
    )
    print(f"detection   recall {fmt(d['recall'])}{ci('claim_recall')}")
    print(f"            precision {fmt(d['precision'])}{ci('claim_precision')}")
    print(
        f"            false contradiction rate {fmt(d['false_contradiction_rate'])}"
        f"{ci('false_contradiction_rate')}"
    )
    print(f"            diagnosis accuracy {fmt(d['diagnosis_accuracy'])}")
    for op, v in d["by_operator"].items():
        print(f"            {op:15s} n={v['n']:3d} recall {fmt(v['recall'])}")
    print(
        f"outputs     bad caught (flag or block) {fmt(o['catch_rate_flag_or_block'])}"
        f"{ci('output_catch_rate')}; blocked {fmt(o['catch_rate_block'])}"
    )
    print(
        f"            clean falsely flagged {fmt(o['false_flag_rate'])}"
        f"{ci('output_false_flag_rate')}; falsely blocked {fmt(o['false_block_rate'])}"
    )
    print(
        f"cost        ~${settings['estimated_cost_usd']} for {settings['model_calls_made']} calls, "
        f"{settings['seconds']}s, {summary['cost']['extraction_issues']} extraction issues"
    )
    print(f"saved {path}")


if __name__ == "__main__":
    raise SystemExit(main())
