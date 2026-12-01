"""Model bake-off: a cheap smoke test to choose which models to use.

For each candidate model it runs the 20 probes (10 extraction, 10 judging) and
reports: valid-JSON rate, extraction recall and precision, judge accuracy, token
use, estimated cost, latency, and cost per fully-correct answer.

IMPORTANT: this is a screening test with fictional examples. It decides which
models are worth trying on the real dev split. It is not a result about Assay.

Run:  python -m assay.llm.bakeoff --config bakeoff.json --max-cost 2.0
Add --dry-run to test the plumbing with a fake model (free, no keys needed).
"""

from __future__ import annotations

import argparse
import json
import statistics
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from assay.config import load_dotenv
from assay.llm.backends import (
    AnthropicBackend,
    EmptyAnswerError,
    FakeBackend,
    OpenRouterBackend,
)
from assay.llm.budget import Budget, BudgetExceededError, Pricing
from assay.llm.cache import DiskCache
from assay.llm.client import LLMBackend, LLMClient, LLMRequest
from assay.llm.probes import (
    EXTRACTION_PROBES,
    EXTRACTION_SCHEMA,
    EXTRACTION_SYSTEM,
    JUDGE_PROBES,
    JUDGE_SCHEMA,
    JUDGE_SYSTEM,
    extraction_values,
    judge_label,
    parse_json_strict,
    score_extraction,
)


@dataclass(frozen=True)
class Candidate:
    name: str
    model: str
    backend: str  # "openrouter" | "anthropic" | "fake"
    price_in: float  # dollars per million input tokens (you supply)
    price_out: float  # dollars per million output tokens (you supply)
    provider: str | None = None  # pin a serving provider (OpenRouter)

    @property
    def pricing(self) -> Pricing:
        return Pricing(self.price_in, self.price_out)


@dataclass(frozen=True)
class CandidateResult:
    name: str
    model: str
    calls: int
    valid_json_rate: float
    extraction_recall: float
    extraction_precision: float
    judge_accuracy: float
    input_tokens: int
    output_tokens: int
    est_cost_usd: float
    mean_latency_s: float | None  # None if every call was served from cache
    fully_correct: int
    cost_per_correct_usd: float | None
    served_by: tuple[str, ...]


def run_candidate(candidate: Candidate, client: LLMClient) -> CandidateResult:
    valid = 0
    total = 0
    recalls: list[float] = []
    precisions: list[float] = []
    judge_correct = 0
    fully_correct = 0
    in_tokens = 0
    out_tokens = 0
    latencies: list[float] = []
    served: set[str] = set()

    def ask(system: str, prompt: str, schema: dict[str, Any]) -> Any | None:
        nonlocal total, valid, in_tokens, out_tokens
        request = LLMRequest(
            model=candidate.model,
            system=system,
            prompt=prompt,
            json_schema=schema,
            provider=candidate.provider,
            max_tokens=512,
        )
        started = time.perf_counter()
        try:
            response = client.complete(request)
        except EmptyAnswerError:
            total += 1  # an empty answer is a failed answer, not a failed candidate
            return None
        elapsed = time.perf_counter() - started
        total += 1
        in_tokens += response.input_tokens
        out_tokens += response.output_tokens
        if not response.cached:
            latencies.append(elapsed)
        if response.served_by:
            served.add(response.served_by)
        parsed = parse_json_strict(response.text)
        if parsed is not None:
            valid += 1
        return parsed

    for probe in EXTRACTION_PROBES:
        parsed = ask(EXTRACTION_SYSTEM, probe.prompt, EXTRACTION_SCHEMA)
        values = extraction_values(parsed) if parsed is not None else None
        if values is None:
            recalls.append(0.0)
            precisions.append(0.0)
            continue
        recall, precision = score_extraction(values, probe.expected)
        recalls.append(recall)
        precisions.append(precision)
        if recall == 1.0 and precision == 1.0:
            fully_correct += 1

    for judge_probe in JUDGE_PROBES:
        parsed = ask(JUDGE_SYSTEM, judge_probe.prompt, JUDGE_SCHEMA)
        if parsed is not None and judge_label(parsed) == judge_probe.expected:
            judge_correct += 1
            fully_correct += 1

    cost = candidate.pricing.cost(in_tokens, out_tokens)
    return CandidateResult(
        name=candidate.name,
        model=candidate.model,
        calls=total,
        valid_json_rate=valid / total if total else 0.0,
        extraction_recall=statistics.fmean(recalls) if recalls else 0.0,
        extraction_precision=statistics.fmean(precisions) if precisions else 0.0,
        judge_accuracy=judge_correct / len(JUDGE_PROBES),
        input_tokens=in_tokens,
        output_tokens=out_tokens,
        est_cost_usd=cost,
        mean_latency_s=statistics.fmean(latencies) if latencies else None,
        fully_correct=fully_correct,
        cost_per_correct_usd=cost / fully_correct if fully_correct else None,
        served_by=tuple(sorted(served)),
    )


def format_table(results: list[CandidateResult]) -> str:
    header = (
        "| name | valid JSON | extr. recall | extr. precision | judge acc. "
        "| est. cost | $/correct | latency | served by |\n"
        "|---|---|---|---|---|---|---|---|---|\n"
    )
    rows = []
    for r in results:
        per_correct = "n/a" if r.cost_per_correct_usd is None else f"${r.cost_per_correct_usd:.5f}"
        latency = "cached" if r.mean_latency_s is None else f"{r.mean_latency_s:.2f}s"
        rows.append(
            f"| {r.name} | {r.valid_json_rate:.0%} | {r.extraction_recall:.0%} "
            f"| {r.extraction_precision:.0%} | {r.judge_accuracy:.0%} "
            f"| ${r.est_cost_usd:.4f} | {per_correct} | {latency} "
            f"| {', '.join(r.served_by) or 'n/a'} |"
        )
    return header + "\n".join(rows)


def load_candidates(path: Path) -> list[Candidate]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Candidate(**item) for item in raw["candidates"]]


def make_backend(candidate: Candidate) -> LLMBackend:
    if candidate.backend == "openrouter":
        return OpenRouterBackend()
    if candidate.backend == "anthropic":
        return AnthropicBackend()
    if candidate.backend == "fake":
        return FakeBackend(
            lambda req: '{"claims": []}' if "claims" in req.prompt else '{"label": "supported"}'
        )
    raise ValueError(f"unknown backend: {candidate.backend}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Assay model bake-off (smoke test)")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--cache-dir", type=Path, default=Path(".cache/llm"))
    parser.add_argument("--max-cost", type=float, default=2.0, help="hard cap in dollars")
    parser.add_argument("--out", type=Path, default=Path("bakeoff_results.json"))
    parser.add_argument("--offline", action="store_true", help="cache only; never call out")
    parser.add_argument("--dry-run", action="store_true", help="swap every backend for a fake")
    args = parser.parse_args(argv)
    load_dotenv()  # API keys come from a git-ignored .env file; names only, never values

    candidates = load_candidates(args.config)
    if args.dry_run:
        candidates = [
            Candidate(c.name, c.model, "fake", c.price_in, c.price_out, c.provider)
            for c in candidates
        ]
    worst_case = Pricing(max(c.price_in for c in candidates), max(c.price_out for c in candidates))
    budget = Budget(max_cost_usd=args.max_cost, pricing=worst_case)
    cache = DiskCache(args.cache_dir)
    prices = {c.model: c.pricing for c in candidates}

    results: list[CandidateResult] = []
    failures: list[tuple[str, str]] = []
    for candidate in candidates:
        client = LLMClient(
            make_backend(candidate),
            cache,
            budget,
            offline=args.offline,
            pricing_by_model=prices,
        )
        print(f"running {candidate.name} ...")
        try:
            results.append(run_candidate(candidate, client))
        except BudgetExceededError:
            raise  # never swallow a budget stop
        except Exception as exc:  # one broken candidate must not abort the others
            failures.append((candidate.name, f"{type(exc).__name__}: {str(exc)[:200]}"))
            print(f"  FAILED: {failures[-1][1]}")

    print()
    print(format_table(results))
    for name, reason in failures:
        print(f"\nFAILED {name}: {reason}")
    print(f"\nbudget used: ${budget.spent_usd:.4f} of ${args.max_cost:.2f}")
    args.out.write_text(
        json.dumps([asdict(r) for r in results], indent=2, default=list), encoding="utf-8"
    )
    print(f"saved {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
