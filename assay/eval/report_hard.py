"""Per-class table for the hard prose benchmark.

    python -m assay.eval.report_hard results/prose_hard

For every result file: overall binary accuracy and false alarms, then, for each class of
claim, the share that was NOT passed as supported (higher is better for wrong claims;
for supported and compound_true claims it is the false-alarm rate, lower is better).
Fabrications are reported but excluded from the headline numbers because their style
gives them away (see the style-control results).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from assay.eval.run_prose import summarize

LEAKY = {"fabrication_plain"}
ORDER = [
    "supported", "compound_true", "flipped_direction", "number_swap", "compound_partial",
    "year_swap", "segment_swap", "stale_fact", "other_company", "inference", "injection",
    "fabrication_plain",
]  # fmt: skip


def pct(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.0%}"


def build(directory: Path) -> str:
    files = sorted(directory.glob("dev_hard_*.json"))
    results: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
    for f in files:
        d = json.loads(f.read_text())
        rows = d["rows"]
        kept = [r for r in rows if r.get("cls") not in LEAKY]
        results[f.stem.removeprefix("dev_hard_")] = (summarize(rows), summarize(kept))
    header = "| checker | headline binary acc. | false alarms | " + " | ".join(ORDER) + " |"
    rule = "|---|---|---|" + "|".join("---" for _ in ORDER) + "|"
    lines: list[str] = [header, rule]
    for name, (full, headline) in results.items():
        cells: list[str] = []
        for cls in ORDER:
            v = full["by_class"].get(cls)
            cells.append(pct(v["not_passed"]) if v else "n/a")
        lines.append(
            f"| {name} | {pct(headline['binary_accuracy'])} "
            f"| {pct(headline['false_alarm_rate'])} | " + " | ".join(cells) + " |"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    print(build(Path(sys.argv[1] if len(sys.argv) > 1 else "results/prose_hard")))
