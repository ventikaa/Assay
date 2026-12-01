# 0001. Model selection (provisional)

- **Date:** 2026-11-30
- **Status:** proposed. Based on a 20-probe smoke test only. Must be confirmed on the benchmark dev split before the final run.

## Context
Assay needs models for four jobs: generating benchmark outputs, extracting claims, judging claims (baseline), and a second judge for robustness. Price lists disagree and say nothing about quality, so candidates were compared with the smoke test in `assay/llm/bakeoff.py` (10 extraction probes, 10 judge probes, fictional companies). Prices come from OpenRouter's public model list read on 2026-11-30. Raw results: `bakeoff_results.json`.

## Smoke-test results (not a benchmark result)
| model | valid JSON | extr. recall | extr. precision | judge acc. | est. cost for 20 calls |
|---|---|---|---|---|---|
| deepseek/deepseek-v4-flash | 100% | 100% | 100% | 100% | $0.0004 |
| z-ai/glm-5.3-flash | 100% | 100% | 93% | 100% | $0.0003 |
| openai/gpt-6-luna | 100% | 100% | 100% | 100% | $0.0009 |
| anthropic/claude-haiku-5.5 | 100% | 100% | 100% | 100% | $0.0012 |
| google/gemini-3.1-flash-lite | 100% | 100% | 100% | 100% | $0.0023 |
| openai/gpt-6.1-terra | 100% | 100% | 100% | 100% | $0.0080 |
| deepseek/deepseek-v4-pro | 85% | 70% | 70% | 100% | $0.0081 |
| google/gemini-3.7-flash | 80% | 60% | 60% | 100% | $0.0214 |
| moonshotai/kimi-k2.6 | 55% | 10% | 10% | 100% | $0.0081 |
| qwen/qwen3.5-flash-02-23 | failed (502 from OpenRouter, twice) | | | | |
| anthropic/claude-sonnet-5.5 | failed (402 payment required: account has no purchased credits) | | | | |

## What the smoke test can and cannot say
- It **screens out** models that fail strict JSON or number parsing (Kimi K2.6 gave empty or non-JSON answers on 45% of calls, probably a reasoning model running out of the 512-token limit; Gemini 3.7 Flash and DeepSeek V4 Pro were inconsistent).
- It **cannot rank** the six models tied near 100%. The probes are too easy, so they saturate.
- A reasoning model failing here does not mean it fails with a larger token limit; it was not retested.

## Proposed choice (pending the dev-split bake-off)
- **Benchmark generation / paraphrase:** deepseek/deepseek-v4-flash (cheapest tied model).
- **Claim extraction:** anthropic/claude-haiku-5.5 or openai/gpt-6-luna (decide on the dev split).
- **Judge baseline:** openai/gpt-6.1-terra. Different family from the generator, so scores are not inflated by self-preference.
- **Second judge for robustness:** anthropic/claude-sonnet-5.5, once the account has credits.
- **Reproducibility:** pin the serving provider for the final run. Several of these models were served by 3 to 7 different providers during the test.

## Consequences
- Estimated model spend for the project stays small (tens of dollars at most), pending real token counts.
- If the dev-split bake-off disagrees, supersede this record.
