# EXP-001. Which model should extract claims? (dev, hard variant)

- **Date:** 2026-12-01
- **Split used:** dev (the tuning split). Test was not touched.
- **Data:** `bench/generated/dev_hard.jsonl`, 200 outputs, 796 claims, 123 incorrect; sha256 recorded in `dev_hard.meta.json`.
- **Hypothesis:** several cheap models can extract claims well enough that the exact numeric checker, not the model, decides.
- **Setup:** pipeline = LLM extractor (temperature 0, JSON schema) -> code parses amounts and resolves periods -> numeric verifier -> rule policy. Alias table 2026-12-01.2 (frozen). One run per model, provider not pinned.
- **Command:** `python -m assay.eval.run --data bench/generated/dev_hard.jsonl --model <id> --workers 4`
- **Result files:** `results/dev_hard/`

| extractor model | span recall | year acc. | metric acc. | claim recall | false contradictions | clean outputs flagged | diagnosis acc. | cost for 200 outputs |
|---|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | 0.0% | 100.0% | $0.098 |
| deepseek/deepseek-v4-flash | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | 0.0% | 100.0% | $0.022 |
| google/gemini-3.1-flash-lite | 99.5% | 98.0% | 100.0% | 99.2% | 0.0% | 6.2% | 100.0% | $0.143 |
| z-ai/glm-5.3-flash | 100.0% | 98.2% | 100.0% | 100.0% | 0.0% | 5.2% | 100.0% | $0.014 |

Not run: `openai/gpt-6-luna` (the provider returned HTTP 429 rate limits on every attempt, including with one worker). `qwen/qwen3.5-flash-02-23` returned 502 errors in the earlier smoke test and was not retried.

## Changes made during this experiment (after seeing dev results)
Dev is the tuning split, so these are allowed, but they are recorded:
1. **Constrained the metric field to the allowed identifiers (JSON schema enum).** The first run had Gemini returning the label ("net income") instead of the identifier ("net_income") so its metric accuracy was 93.4%, which cut its claim recall to 87.8% and flagged 13.5% of clean outputs. My prompt had listed "name = label", which invited that. After the fix its metric accuracy was 100%.
2. **Stopped generating ambiguous error types in the hard variant.** One "wrong number" claim equalled the company's cash in another fiscal year, so the verifier (correctly) called it a wrong-period error. Random wrong numbers that coincide with a real value elsewhere are now rejected. The easy variant was left unchanged because the reviewed hand-check sample depends on it.

## What this does and does not show
- **Cheap models can extract these claims.** Two of the four are at 100% on every measure, and the cheapest of the four costs about $0.014 per 200 outputs.
- **It does not rank the top models.** With five dev companies the confidence intervals collapse to zero width when everything is right, which means the intervals say nothing here. Differences of 0 to 2 points are noise.
- **The remaining failures are in period reading, and they are safe failures.** Gemini (year accuracy 98.0%) and GLM (98.2%) sometimes read a period phrase wrongly or incompletely; the verifier then finds no trusted value and **flags** the output (6.2% and 5.2% of clean outputs), it does not wrongly block. That is the design working.
- **The benchmark is still easy for a good extractor** (templated text, exact checker). A model that is perfect here may not be perfect on real prose. See LIMITATIONS.md.

## Follow-up
- Choose the default extractor by cost among the models at 100%: **deepseek/deepseek-v4-flash** ($0.022 per 200 outputs vs $0.098 for Haiku 5.5). Pin one serving provider for the final run.
- Check the period-reading failures of Gemini and GLM by feature before dropping either.
- Retry gpt-6-luna later.
- Final model choice is confirmed on calibration and, once, on test.

## Test-set run log
| Date | Commit | Reason for running | Results file |
|---|---|---|---|
| none yet | | | |
