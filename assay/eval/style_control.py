"""Style control: can a trivial model tell invented text from real filing text?

If a bag-of-words model that has never read a filing can separate the model-written
fabrications from genuine filing sentences, then a checker may be catching the STYLE of
the fabrication, not the missing facts. This control measures that.

Method: a Naive Bayes classifier over words and word pairs, trained to say "filing
sentence" vs "model-written", scored by AUROC with leave-one-company-out folds (it never
trains on the company it is tested on). 0.5 means it cannot tell them apart; 1.0 means
the style alone gives them away.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path

from assay.eval.run_prose import auroc

_TOKEN = re.compile(r"[a-z0-9$%']+")


def features(text: str) -> list[str]:
    words = _TOKEN.findall(text.lower())
    return words + [f"{a}_{b}" for a, b in zip(words, words[1:], strict=False)]


class NaiveBayes:
    def __init__(self) -> None:
        self.counts: dict[int, Counter[str]] = {0: Counter(), 1: Counter()}
        self.docs = {0: 0, 1: 0}

    def fit(self, texts: list[str], labels: list[int]) -> NaiveBayes:
        for text, label in zip(texts, labels, strict=True):
            self.counts[label].update(features(text))
            self.docs[label] += 1
        return self

    def score(self, text: str) -> float:
        """Log-odds that the text is model-written (label 1)."""
        vocab = len(set(self.counts[0]) | set(self.counts[1])) + 1
        totals = {k: sum(c.values()) for k, c in self.counts.items()}
        total = 0.0
        for f in features(text):
            p1 = (self.counts[1][f] + 1) / (totals[1] + vocab)
            p0 = (self.counts[0][f] + 1) / (totals[0] + vocab)
            total += math.log(p1 / p0)
        return total + math.log((self.docs[1] + 1) / (self.docs[0] + 1))


def leave_one_company_out_auroc(
    real: list[tuple[str, str]], invented: list[tuple[str, str]]
) -> float | None:
    """Each item is (company, sentence). Returns the mean AUROC over held-out companies."""
    companies = sorted({c for c, _ in real} & {c for c, _ in invented})
    results: list[float] = []
    for held in companies:
        train = [(t, 0) for c, t in real if c != held] + [(t, 1) for c, t in invented if c != held]
        test_real = [t for c, t in real if c == held]
        test_inv = [t for c, t in invented if c == held]
        if not train or not test_real or not test_inv:
            continue
        model = NaiveBayes().fit([t for t, _ in train], [lab for _, lab in train])
        value = auroc([model.score(t) for t in test_inv], [model.score(t) for t in test_real])
        if value is not None:
            results.append(value)
    return sum(results) / len(results) if results else None


def main() -> int:
    split = "dev"
    gen = Path("bench/generated")
    base = [json.loads(line) for line in (gen / f"prose_{split}.jsonl").read_text().splitlines()]
    real = [(c["ticker"], c["sentence"]) for c in base if c["label"] == "supported"]
    hard = [
        json.loads(line) for line in (gen / f"prose_{split}_hard.jsonl").read_text().splitlines()
    ]
    flowery = [
        json.loads(line) for line in (gen / f"prose_{split}_extra.jsonl").read_text().splitlines()
    ]
    groups = {
        "model-written, promotional voice": [
            c for c in flowery if c["error_type"] == "fabricated_fact"
        ],
        "model-written, asked for plain filing style": [
            c for c in hard if c["extra"].get("class") == "fabrication_plain"
        ],
        "style-matched (real sentence, invented names and figures)": [
            c for c in hard if c["extra"].get("class") == "fabrication_matched"
        ],
    }
    for name, rows in groups.items():
        invented = [(r["ticker"], r["sentence"]) for r in rows]
        value = leave_one_company_out_auroc(real, invented)
        shown = "n/a" if value is None else f"{value:.3f}"
        print(f"{name:58s} n={len(invented):3d}  style-only AUROC = {shown}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
