# EXP-004. Prose checkers after fixing the label problems (dev)

> **Note (EXP-005):** the judge numbers below used the first judge prompt, which let unsupported conclusions through. The prompt was later tightened; see EXP-005 for current numbers.

Supersedes EXP-002 and EXP-003. Those used a dataset with problems found afterwards (below); their result files are kept in `results/prose_v1/` for the record.

- **Date:** 2026-12-01
- **Split:** dev (tuning split). Test untouched.
- **What was fixed, and why:**
  1. **Meaning drift in rewrites.** Investigating the "genuine claims called contradicted" in EXP-003 showed 4 of 7 were one P&G sentence whose rewrite changed the meaning ("No *other* customer... 10%" became "No *single* customer... 10%", false because Walmart is 16%). The judges were right and the label was wrong. Fix: a negation-count check, and an independent equivalence check by a *different model family* (rewriter DeepSeek, checker Haiku) that must say the rewrite states exactly the same facts. The checker rejected subtle drifts the number and direction checks could not see (an added causal link, a dropped "Base Volume" attribution, "consists of" turned into "due to").
  2. **Context-dependent and junk sentences.** Sentences with words like "other", "such", "same", and footnote lines starting "(2)", are no longer used as claims.
  3. **Noisy "unsupported" labels.** An other-company sentence is now used only if it contains a company-specific figure (not a year or small whole number) that does **not appear anywhere in the target filing**, even rescaled between millions and billions. A filing that never mentions the figure cannot support the sentence.
  4. **Selection effect.** Measured (below) and found not to make the set easier.
- **Data:** `prose_dev.jsonl` 666 claims ({'supported': 297, 'unsupported': 300, 'contradicted': 69}); reworded `prose_dev_para.jsonl` 572 claims ({'supported': 257, 'unsupported': 255, 'contradicted': 60}). 94 claims (14%) failed a rewrite check and were dropped (previously 20%). Rewrite cost $0.0424 per pass.
- **Result files:** `results/prose/`

| checker | wording | claims | binary acc. | bad-claim recall | false alarms | contradicted recall | contradiction precision* |
|---|---|---|---|---|---|---|---|
| Word overlap, 0.8 | original | 666 | 88.1% | 82.9% | 5.4% | 0.0% | n/a |
| Word overlap, 0.8 | reworded | 572 | 64.7% | 95.6% | 73.2% | 0.0% | n/a |
| Word overlap, exact | original | 666 | 95.8% | 100.0% | 9.4% | 0.0% | n/a |
| Word overlap, exact | reworded | 572 | 56.1% | 100.0% | 97.7% | 0.0% | n/a |
| GLM 5.3 Flash judge | original | 666 | 99.8% | 100.0% | 0.3% | 98.6% | 100.0% |
| GLM 5.3 Flash judge | reworded | 572 | 99.0% | 99.7% | 1.9% | 98.3% | 100.0% |
| DeepSeek V4 Flash judge | original | 666 | 98.8% | 100.0% | 2.7% | 100.0% | 93.2% |
| DeepSeek V4 Flash judge | reworded | 572 | 98.8% | 99.7% | 2.3% | 98.3% | 93.7% |
| Haiku 5.5 judge | original | 666 | 100.0% | 100.0% | 0.0% | 98.6% | 100.0% |
| Haiku 5.5 judge | reworded | 572 | 99.5% | 100.0% | 1.2% | 98.3% | 98.3% |

\* contradiction precision counts supported and flipped-sentence claims only.

## What this shows
- **The earlier "false alarms" were mostly label noise, not judge errors.** With the label problems fixed, judges on reworded claims reach **98.8 to 99.5% binary accuracy** and false alarm rates of **1.2 to 2.3%** (they were 4 to 6% before). The drop in errors came from fixing the data, not the judges.
- **Reworded claims are now only slightly harder than the originals** (Haiku 100.0% to 99.5%, GLM 99.8% to 99.0%), so the judges are robust to rewording on this benchmark.
- **The word-overlap baseline still collapses on rewording** (exact-match 95.8% to 56.1%, with 97.7% false alarms) and never detects a contradiction.
- **Donor labels are now reliable.** Across 255 to 300 other-company claims, judges said "supported" for 0 (Haiku, DeepSeek) and 1 (GLM, reworded) of them. The 9 to 29 they called "contradicted" per judge are consistent with the filing stating something different on the same topic.
- **No selection bias found.** In original wording, claims that were later dropped were not harder for the judges:
- Haiku: kept 572 -> binary 100.0%, false alarms 0.0% | dropped 94 -> binary 100.0%, false alarms 0.0%
- DeepSeek: kept 572 -> binary 98.6%, false alarms 3.1% | dropped 94 -> binary 100.0%, false alarms 0.0%
- GLM: kept 572 -> binary 100.0%, false alarms 0.0% | dropped 94 -> binary 98.9%, false alarms 2.5%

## What this does NOT show
- **The benchmark is still easy for a judge.** The claim names the filing, the right passage is retrieved within the top 5 almost always, and contradictions are one-word flips. Near-perfect scores are expected and should not be quoted as real-world accuracy.
- **Four genuine claims are still called contradicted** (by 1 or 2 of 3 judges; none by all three). They are mostly multi-year "increased 44 and 46 basis points for fiscal 2025 and 2024, respectively" sentences and one "did not have any" sentence. They are not fully diagnosed. The judges disagree with each other, which points to judge noise on year-mapped lists rather than a label problem.
- **The equivalence checker is one model's opinion.** It catches drift a person would catch, but it can miss some, and no human has reviewed a sample of rewrites yet.
- **Calibration has been regenerated but not reworded or evaluated**, and test has not been generated.
- **Still unmeasured:** a local grounding model (HHEM and similar) against the LLM judges.

## Follow-up
1. Hand-check about 30 rewrites and 30 other-company claims (the sheet comes next; about 20 minutes).
2. Read the 4 remaining false contradictions.
3. Make the benchmark harder: claims that do not name the filing, number-swap contradictions, multi-sentence evidence.
4. Reword calibration, then freeze every choice before touching test.

## Test-set run log
| Date | Commit | Reason for running | Results file |
|---|---|---|---|
| none yet | | | |
