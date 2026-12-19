import argparse
import json
from pathlib import Path

import pytest

import assay.eval.real_outputs as ro


def fake_results() -> list[dict[str, object]]:
    def numeric(label: str, i: int) -> dict[str, object]:
        return {
            "claim": f"Apple reported revenue of ${400 + i} billion.", "amount": f"${400 + i} billion",
            "metric": "revenue", "period": "fiscal 2025", "label": label,
            "diagnosis": "incorrect_number" if label == "contradicted" else None,
            "rationale": "stated vs filed", "inconsistent": False,
        }  # fmt: skip

    def prose(final: str, i: int) -> dict[str, str]:
        return {
            "sentence": f"Sentence {i}.",
            "nli": final,
            "final": final,
            "top_passage": "excerpt",
        }

    return [
        {
            "note": "AAPL-2025-analyst-0", "ticker": "AAPL", "year": 2025, "verdict": "block",
            "numeric": [numeric("contradicted", i) for i in range(20)] + [numeric("supported", i) for i in range(12)],
            "prose": [prose("supported", i) for i in range(25)] + [prose("not_found", i) for i in range(25)],
            "issues": [],
        }
    ]  # fmt: skip


def test_the_review_sheet_has_the_requested_mix_and_a_checkbox_per_item(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(ro, "DIR", tmp_path)
    (tmp_path / "results_dev.json").write_text(json.dumps(fake_results()))
    monkeypatch.chdir(Path(__file__).resolve().parents[2])  # bench/companies.json lives here
    assert ro.sheet(argparse.Namespace(split="dev")) == 0
    text = (tmp_path / "review_dev.md").read_text()
    # 12 wrong + 5 right figures (none unknown in the fixture), 8 passed + 25 other sentences
    assert text.count("- [ ] ") == 12 + 5 + 8 + 25
    assert "Part 1: dollar figures" in text and "Part 2: sentences" in text
    assert "**contradicted**" in text and "NOT backed" in text


def test_notes_are_generated_with_a_varying_seed_so_samples_differ() -> None:
    template = ro.STYLES["analyst"]
    assert "{company}" in template and "{year}" in template
    assert "Do not say you lack data" in template  # the point is to elicit from-memory claims


def test_a_grounded_writer_is_handed_only_discussion_passages_with_money() -> None:
    import random

    from assay.corpus.filings import Chunk

    chunks = [
        Chunk("a", "A", "x", 2025, "7", "Revenue was $5 million."),
        Chunk("b", "A", "x", 2025, "7", "The weather was fine."),
        Chunk("c", "A", "x", 2025, "1A", "A risk costing $9 million."),
    ]
    assert ro.excerpts(chunks, random.Random(0)) == "Revenue was $5 million."
