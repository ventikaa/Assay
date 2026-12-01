import json
from decimal import Decimal
from pathlib import Path

from assay.llm import Budget, DiskCache, FakeBackend, LLMClient, LLMRequest, Pricing
from assay.llm.bakeoff import Candidate, format_table, main, run_candidate
from assay.llm.probes import (
    EXTRACTION_PROBES,
    JUDGE_PROBES,
    extraction_values,
    judge_label,
    parse_json_strict,
    score_extraction,
)


def oracle(request: LLMRequest) -> str:
    """A perfect model: looks up the right answer for each probe."""
    for probe in EXTRACTION_PROBES:
        if probe.text in request.prompt:
            claims = [{"metric": "m", "value": float(v), "unit": "u"} for v in probe.expected]
            return json.dumps({"claims": claims})
    for judge_probe in JUDGE_PROBES:
        if judge_probe.passage in request.prompt and judge_probe.claim in request.prompt:
            return json.dumps({"label": judge_probe.expected})
    raise AssertionError("prompt did not match any probe")


def make_client(tmp_path: Path, responder: object) -> LLMClient:
    return LLMClient(
        FakeBackend(responder),  # type: ignore[arg-type]
        DiskCache(tmp_path),
        Budget(max_calls=100),
    )


CANDIDATE = Candidate("test", "test-model", "fake", price_in=1.0, price_out=2.0)


def test_perfect_model_scores_perfectly(tmp_path: Path) -> None:
    result = run_candidate(CANDIDATE, make_client(tmp_path, oracle))
    assert result.calls == 20
    assert result.valid_json_rate == 1.0
    assert result.extraction_recall == 1.0
    assert result.extraction_precision == 1.0
    assert result.judge_accuracy == 1.0
    assert result.fully_correct == 20
    assert result.cost_per_correct_usd is not None


def test_code_fenced_json_counts_as_invalid(tmp_path: Path) -> None:
    def fenced(request: LLMRequest) -> str:
        return "```json\n" + oracle(request) + "\n```"

    result = run_candidate(CANDIDATE, make_client(tmp_path, fenced))
    assert result.valid_json_rate == 0.0
    assert result.fully_correct == 0
    assert result.cost_per_correct_usd is None


def test_always_wrong_judge_scores_zero(tmp_path: Path) -> None:
    def wrong_judge(request: LLMRequest) -> str:
        if "Claim:" in request.prompt:
            return '{"label": "not_enough_info"}'
        return oracle(request)

    result = run_candidate(CANDIDATE, make_client(tmp_path, wrong_judge))
    # only 2 of the 10 judge probes truly are not_enough_info, so accuracy is 0.2
    assert result.judge_accuracy == 0.2


def test_second_run_is_served_from_cache(tmp_path: Path) -> None:
    client = make_client(tmp_path, oracle)
    run_candidate(CANDIDATE, client)
    again = run_candidate(CANDIDATE, client)
    assert again.mean_latency_s is None  # nothing was called, so no latency measured
    assert client.budget.calls == 20


def test_parse_json_strict_keeps_exact_decimals() -> None:
    parsed = parse_json_strict('{"claims": [{"metric": "x", "value": 0.184, "unit": "u"}]}')
    assert extraction_values(parsed) == [Decimal("0.184")]


def test_parse_json_strict_rejects_prose() -> None:
    assert parse_json_strict("Sure! Here you go: {}") is None


def test_extraction_values_rejects_malformed_shapes() -> None:
    assert extraction_values({"claims": "nope"}) is None
    assert extraction_values({"claims": [{"metric": "x"}]}) is None
    assert extraction_values({"claims": [{"value": True}]}) is None
    assert extraction_values({"claims": [{"value": "4"}]}) is None


def test_score_extraction_matches_each_expected_value_once() -> None:
    expected = (Decimal("1"), Decimal("2"))
    assert score_extraction([Decimal("1"), Decimal("1")], expected) == (0.5, 0.5)
    assert score_extraction([], expected) == (0.0, 0.0)


def test_judge_label_validates_the_label() -> None:
    assert judge_label({"label": "supported"}) == "supported"
    assert judge_label({"label": "maybe"}) is None
    assert judge_label("supported") is None


def test_format_table_has_one_row_per_candidate(tmp_path: Path) -> None:
    result = run_candidate(CANDIDATE, make_client(tmp_path, oracle))
    table = format_table([result, result])
    assert table.count("| test |") == 2


def test_dry_run_main_needs_no_keys(tmp_path: Path) -> None:
    config = tmp_path / "bakeoff.json"
    config.write_text(
        json.dumps(
            {
                "candidates": [
                    {
                        "name": "a",
                        "model": "m",
                        "backend": "openrouter",
                        "price_in": 1.0,
                        "price_out": 1.0,
                        "provider": None,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    out = tmp_path / "out.json"
    code = main(
        [
            "--config",
            str(config),
            "--cache-dir",
            str(tmp_path / "cache"),
            "--out",
            str(out),
            "--dry-run",
        ]
    )
    assert code == 0
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert saved[0]["calls"] == 20


def test_cost_uses_candidate_pricing() -> None:
    assert Pricing(1.0, 2.0).cost(1_000_000, 1_000_000) == 3.0


def test_empty_answer_counts_as_invalid_not_a_crash(tmp_path: Path) -> None:
    from assay.llm import EmptyAnswerError

    def empty(request: LLMRequest) -> str:
        raise EmptyAnswerError("no text")

    result = run_candidate(CANDIDATE, make_client(tmp_path, empty))
    assert result.calls == 20
    assert result.valid_json_rate == 0.0
    assert result.fully_correct == 0
