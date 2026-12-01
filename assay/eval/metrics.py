"""Scoring a validator run against the benchmark's known answers.

Positive = an incorrect claim. A claim is "caught" when the verifier says
CONTRADICTED. Unmatched ground-truth claims (the extractor missed them) count as
misses, so extraction failures lower recall instead of hiding.

Uncertainty: outputs from one company are not independent (same filings, same
tags), so confidence intervals resample COMPANIES, not individual outputs.
"""

from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ClaimResult:
    gt_id: str
    operator: str | None
    error_type: str | None
    gt_incorrect: bool
    matched: bool  # an extracted claim overlaps this ground-truth claim
    metric_ok: bool = False
    year_ok: bool = False
    value_ok: bool = False
    company_ok: bool = False
    finding: str | None = None  # supported | contradicted | not_found | ...
    diagnosed: str | None = None
    consistency_flag: bool = False  # the evidence-free check flagged this claim


@dataclass
class OutputResult:
    output_id: str
    ticker: str
    has_error: bool
    verdict: str  # pass | flag | block
    claims: list[ClaimResult] = field(default_factory=list)
    n_extracted: int = 0
    issues: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    features: list[str] = field(default_factory=list)


def _ratio(num: int, den: int) -> float | None:
    return num / den if den else None


def summarize(results: list[OutputResult], with_features: bool = True) -> dict[str, Any]:
    claims = [c for r in results for c in r.claims]
    matched = [c for c in claims if c.matched]
    incorrect = [c for c in claims if c.gt_incorrect]
    correct = [c for c in claims if not c.gt_incorrect]
    caught = [c for c in incorrect if c.finding == "contradicted"]
    flagged_correct = [c for c in correct if c.finding == "contradicted"]
    all_contradicted = [c for c in matched if c.finding == "contradicted"]

    bad = [r for r in results if r.has_error]
    clean = [r for r in results if not r.has_error]

    by_operator: dict[str, dict[str, float | None]] = {}
    for op in sorted({c.operator for c in incorrect if c.operator}):
        group = [c for c in incorrect if c.operator == op]
        by_operator[op] = {
            "n": len(group),
            "recall": _ratio(sum(c.finding == "contradicted" for c in group), len(group)),
        }

    by_feature: dict[str, dict[str, Any]] = {}
    if with_features:
        for feature in sorted({f for r in results for f in r.features}):
            sub = summarize([r for r in results if feature in r.features], with_features=False)
            by_feature[feature] = {
                "outputs": sub["outputs"],
                "span_recall": sub["extraction"]["span_recall"],
                "value_accuracy": sub["extraction"]["value_accuracy"],
                "year_accuracy": sub["extraction"]["year_accuracy"],
                "claim_recall": sub["claim_detection"]["recall"],
                "false_flag_rate": sub["output_level"]["false_flag_rate"],
            }

    return {
        "by_feature": by_feature,
        "outputs": len(results),
        "claims": len(claims),
        "incorrect_claims": len(incorrect),
        "extraction": {
            "span_recall": _ratio(len(matched), len(claims)),
            "metric_accuracy": _ratio(sum(c.metric_ok for c in matched), len(matched)),
            "year_accuracy": _ratio(sum(c.year_ok for c in matched), len(matched)),
            "company_accuracy": _ratio(sum(c.company_ok for c in matched), len(matched)),
            "value_accuracy": _ratio(sum(c.value_ok for c in matched), len(matched)),
        },
        "claim_detection": {
            "recall": _ratio(len(caught), len(incorrect)),
            "precision": _ratio(
                sum(c.gt_incorrect for c in all_contradicted), len(all_contradicted)
            ),
            "false_contradiction_rate": _ratio(len(flagged_correct), len(correct)),
            "by_operator": by_operator,
            "internal_inconsistency": {
                "n": len([c for c in incorrect if c.operator == "self_contradict"]),
                "caught_by_consistency_check": _ratio(
                    sum(c.consistency_flag for c in incorrect if c.operator == "self_contradict"),
                    len([c for c in incorrect if c.operator == "self_contradict"]),
                ),
                # By design the correct side of a conflicting pair is flagged too, so a
                # nonzero count here is expected; it equals the number of conflicts.
                "correct_claims_flagged_by_consistency_check": sum(
                    c.consistency_flag for c in correct
                ),
            },
            "diagnosis_accuracy": _ratio(
                sum(
                    c.diagnosed == c.error_type
                    or (c.error_type == "internal_inconsistency" and c.consistency_flag)
                    for c in caught
                ),
                len(caught),
            ),
        },
        "output_level": {
            "bad_outputs": len(bad),
            "clean_outputs": len(clean),
            "catch_rate_flag_or_block": _ratio(sum(r.verdict != "pass" for r in bad), len(bad)),
            "catch_rate_block": _ratio(sum(r.verdict == "block" for r in bad), len(bad)),
            "false_flag_rate": _ratio(sum(r.verdict != "pass" for r in clean), len(clean)),
            "false_block_rate": _ratio(sum(r.verdict == "block" for r in clean), len(clean)),
        },
        "cost": {
            "input_tokens": sum(r.input_tokens for r in results),
            "output_tokens": sum(r.output_tokens for r in results),
            "extraction_issues": sum(r.issues for r in results),
        },
    }


KEY_METRICS: dict[str, tuple[str, str]] = {
    "span_recall": ("extraction", "span_recall"),
    "claim_recall": ("claim_detection", "recall"),
    "claim_precision": ("claim_detection", "precision"),
    "false_contradiction_rate": ("claim_detection", "false_contradiction_rate"),
    "output_catch_rate": ("output_level", "catch_rate_flag_or_block"),
    "output_false_flag_rate": ("output_level", "false_flag_rate"),
}


def bootstrap_by_company(
    results: list[OutputResult], n_resamples: int = 1000, seed: int = 0
) -> dict[str, tuple[float | None, float | None]]:
    """95% intervals from resampling companies with replacement."""
    groups: dict[str, list[OutputResult]] = defaultdict(list)
    for r in results:
        groups[r.ticker].append(r)
    tickers = sorted(groups)
    rng = random.Random(seed)
    samples: dict[str, list[float]] = {k: [] for k in KEY_METRICS}
    for _ in range(n_resamples):
        drawn = [t for t in (rng.choice(tickers) for _ in tickers)]
        resample = [r for t in drawn for r in groups[t]]
        summary = summarize(resample)
        for name, (section, key) in KEY_METRICS.items():
            value = summary[section][key]
            if value is not None:
                samples[name].append(value)
    intervals: dict[str, tuple[float | None, float | None]] = {}
    for name, values in samples.items():
        if len(values) < 20:
            intervals[name] = (None, None)
            continue
        values.sort()
        intervals[name] = (values[int(0.025 * len(values))], values[int(0.975 * len(values)) - 1])
    return intervals


def per_company(results: list[OutputResult]) -> dict[str, dict[str, Any]]:
    groups: dict[str, list[OutputResult]] = defaultdict(list)
    for r in results:
        groups[r.ticker].append(r)
    return {t: summarize(rs) for t, rs in sorted(groups.items())}
