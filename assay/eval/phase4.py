"""Choose the cascade threshold on calibration claims, then test it on data it never saw.

    python -m assay.eval.phase4 --judge anthropic_claude-haiku-5.5

Inputs are result files already produced by the checkers (the local NLI model's score for
every claim, and the judge's verdict for every claim), so choosing and testing a threshold
costs nothing. A claim is PASSED at threshold t when the local score is at least t AND the
judge says supported. That is exactly what `CascadeVerifier` does at run time.

The threshold is chosen ONLY from the calibration companies' wrong claims, with the
guarantee in `assay.core.conformal`. It is then reported on:
  calibration  the data it was chosen on (in-sample: the guarantee applies on average)
  dev          the hard dev claims (never used to choose it, same kind of claims)
  VitaminC and WikiBio   outside data, where the guarantee is NOT expected to hold
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from assay.core.conformal import ThresholdChoice, choose_threshold

GRID = [round(i / 100, 2) for i in range(0, 101)]
LEAKY = {"fabrication_plain"}  # excluded: their style gives them away (EXP-006)


def load_rows(path: Path) -> dict[str, dict[str, Any]]:
    return {r["id"]: r for r in json.loads(path.read_text("utf-8"))["rows"]}


def join_prose(
    nli: dict[str, dict[str, Any]], judge: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    out = []
    for i, r in nli.items():
        if r.get("cls") in LEAKY or i not in judge:
            continue
        out.append(
            {
                "id": i,
                "wrong": r["gt"] != "supported",
                "cls": r["cls"],
                "local": r["score"],
                "judge_supported": judge[i]["pred"] == "supported",
            }
        )
    return out


def passed(row: dict[str, Any], t: float) -> bool:
    return bool(row["local"] >= t and row["judge_supported"])


def evaluate(rows: list[dict[str, Any]], t: float) -> dict[str, Any]:
    wrong = [r for r in rows if r["wrong"]]
    good = [r for r in rows if not r["wrong"]]
    return {
        "claims": len(rows),
        "wrong": len(wrong),
        "miss_rate": sum(passed(r, t) for r in wrong) / len(wrong) if wrong else None,
        "false_alarm_rate": sum(not passed(r, t) for r in good) / len(good) if good else None,
        "share_sent_to_judge": sum(r["local"] >= t for r in rows) / len(rows) if rows else None,
    }


def choose(rows: list[dict[str, Any]], alpha: float) -> ThresholdChoice:
    wrong = [r for r in rows if r["wrong"]]
    return choose_threshold(GRID, lambda i, t: passed(wrong[i], t), len(wrong), alpha)


def choose_cost_aware(
    rows: list[dict[str, Any]], alpha: float, max_extra_false_alarms: float
) -> tuple[float | None, ThresholdChoice]:
    """The largest threshold that still keeps the miss-rate promise and costs few false alarms.

    Step 1 (conformal): the smallest threshold whose corrected miss rate is at most alpha.
    Step 2 (cost): among thresholds at or above it, take the LARGEST whose false-alarm rate
    is at most `max_extra_false_alarms` above the false-alarm rate of the judge alone
    (threshold 0). A larger threshold sends fewer claims to the judge, so it is cheaper.
    Passing is monotone in the threshold, so a larger threshold can only lower the miss rate:
    the step-1 promise still holds. Step 2 uses only calibration claims.
    """
    floor = choose(rows, alpha)
    if floor.threshold is None:
        return None, floor
    judge_alone = evaluate(rows, 0.0)["false_alarm_rate"] or 0.0
    best = floor.threshold
    for t in GRID:
        if t < floor.threshold:
            continue
        fa = evaluate(rows, t)["false_alarm_rate"] or 0.0
        if fa <= judge_alone + max_extra_false_alarms:
            best = t
    return best, floor


def outside_rows(path: Path, kind: str, judge_path: Path) -> list[dict[str, Any]]:
    nli = load_rows(path)
    judge = load_rows(judge_path)
    rows = []
    for i, r in nli.items():
        if i not in judge:
            continue
        if kind == "vitaminc":
            wrong = r["gt"] != "SUPPORTS"
        else:  # wikibio: any inaccuracy counts as wrong
            wrong = r["annotation"] != "accurate"
        rows.append({"id": i, "wrong": wrong, "cls": kind, "local": r["score"],
                     "judge_supported": judge[i]["pred"] == "supported"})  # fmt: skip
    return rows


def fmt(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1%}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calibrate and test the cascade threshold")
    parser.add_argument("--judge", default="anthropic_claude-haiku-5.5")
    parser.add_argument("--hard-dir", type=Path, default=Path("results/prose_hard"))
    parser.add_argument("--external-dir", type=Path, default=Path("results/external"))
    parser.add_argument("--max-extra-false-alarms", type=float, default=0.02)
    parser.add_argument("--out", type=Path, default=Path("results/phase4/thresholds.json"))
    args = parser.parse_args(argv)

    def hard(split: str) -> list[dict[str, Any]]:
        prefix = "dev" if split == "dev" else "calibration"
        nli = load_rows(args.hard_dir / f"{prefix}_hard_nli_t0.8_parts.json")
        judge = load_rows(args.hard_dir / f"{prefix}_hard_llm_{args.judge}_parts.json")
        return join_prose(nli, judge)

    calibration, dev = hard("calibration"), hard("dev")
    judge_key = args.judge.replace("anthropic_", "").replace("z-ai_", "")
    external = {
        "VitaminC": outside_rows(
            args.external_dir / "vitaminc_nli.json", "vitaminc",
            args.external_dir / f"vitaminc_llm_{args.judge}.json",
        ),
        "WikiBio": outside_rows(
            args.external_dir / "wikibio_nli.json", "wikibio",
            args.external_dir / f"wikibio_llm_{args.judge}.json",
        ),
    }  # fmt: skip
    report: dict[str, Any] = {
        "judge": args.judge,
        "calibration_claims": len(calibration),
        "choices": {},
    }
    print(f"judge: {args.judge}; calibration claims {len(calibration)} "
          f"({sum(r['wrong'] for r in calibration)} wrong)")  # fmt: skip
    for alpha in (0.10, 0.05, 0.02):
        t, floor = choose_cost_aware(calibration, alpha, args.max_extra_false_alarms)
        print(f"\nalpha = {alpha:.0%}: ", end="")
        if t is None:
            print(f"cannot be certified with {floor.n_wrong} wrong claims "
                  f"(smallest possible alpha {floor.minimum_alpha:.1%})")  # fmt: skip
            continue
        print(f"safety floor tau = {floor.threshold} (corrected bound {floor.bound:.3f}); "
              f"cost-aware tau = {t}")  # fmt: skip
        results = {"calibration": evaluate(calibration, t), "dev (hard)": evaluate(dev, t)}
        results.update({name: evaluate(rows, t) for name, rows in external.items()})
        for name, r in results.items():
            print(f"   {name:12s} miss {fmt(r['miss_rate']):>6s} (promise <= {alpha:.0%}) | "
                  f"false alarms {fmt(r['false_alarm_rate']):>6s} | judge needed for "
                  f"{fmt(r['share_sent_to_judge']):>6s}")  # fmt: skip
        report["choices"][str(alpha)] = {
            "tau": t, "safety_floor": floor.threshold, "bound": floor.bound,
            "n_wrong": floor.n_wrong, "results": results,
        }  # fmt: skip
    chosen = report["choices"].get("0.05")
    if chosen:
        report["production"] = {
            "alpha": 0.05, "max_extra_false_alarms": args.max_extra_false_alarms,
            "tau": chosen["tau"], "judge": args.judge, "calibration_claims": len(calibration),
            "calibration_wrong_claims": chosen["n_wrong"],
            "note": "chosen on calibration companies only; see EXP-008 for where it fails",
        }  # fmt: skip
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"\nsaved {args.out}  (judge key {judge_key})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
