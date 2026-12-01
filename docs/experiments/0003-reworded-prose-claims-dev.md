# EXP-003. Do prose checkers still work when the claims are reworded? (dev)

> **Superseded by EXP-004.** The dataset used here had label problems found afterwards: meaning drift in rewrites, generic other-company claims, junk footnote sentences. Kept for the record; do not quote these numbers.

- **Date:** 2026-12-01
- **Split:** dev (tuning split). Test untouched.
- **Change from EXP-002:** every claim was reworded by a model (`deepseek/deepseek-v4-flash`, temperature 0) under automatic checks, and scoring was split into two labels (supported vs not supported) with contradiction precision measured only on claims whose truth about contradiction is known.
- **Data:** `bench/generated/prose_dev_para.jsonl`: 555 of 693 claims survived the checks ({'supported': 243, 'unsupported': 231, 'contradicted': 81}). Mean word similarity to the original: 0.562 (1.0 would be identical). Paraphrasing cost $0.0148.
- **Dropped by the checks (138):** {'the direction of change must stay the same': 45, 'the numbers changed; keep every number exactly': 85, "answer was not valid JSON with a 'rewrite' field": 2, 'must be exactly one sentence ending in a full stop': 4, 'too close to the original; use clearly different wording': 2}.
- **Result files:** `results/prose/dev_para_*.json` (reworded) and `results/prose/dev_*.json` (original). Both versions below were recomputed with the same scoring code.

| checker | claims | binary accuracy | bad-claim recall | false alarms | contradicted recall | contradiction precision* |
|---|---|---|---|---|---|---|
| Word overlap, threshold 0.8 (original) | 693 | 85.7% | 77.9% | 4.0% | 0.0% | n/a |
| Word overlap, threshold 0.8 (reworded) | 555 | 65.2% | 93.6% | 71.2% | 0.0% | n/a |
| Word overlap, exact match (original) | 693 | 97.5% | 100.0% | 5.7% | 0.0% | n/a |
| Word overlap, exact match (reworded) | 555 | 56.8% | 100.0% | 98.8% | 0.0% | n/a |
| GLM 5.3 Flash judge (original) | 693 | 98.8% | 99.0% | 1.3% | 96.8% | 100.0% |
| GLM 5.3 Flash judge (reworded) | 555 | 96.8% | 98.7% | 5.8% | 98.8% | 95.2% |
| DeepSeek V4 Flash judge (original) | 693 | 98.1% | 99.0% | 3.0% | 98.9% | 97.9% |
| DeepSeek V4 Flash judge (reworded) | 555 | 96.9% | 98.7% | 5.3% | 96.3% | 94.0% |
| Haiku 5.5 judge (original) | 693 | 99.6% | 99.5% | 0.3% | 98.9% | 100.0% |
| Haiku 5.5 judge (reworded) | 555 | 97.7% | 99.0% | 4.1% | 98.8% | 93.0% |

\* contradiction precision counts only supported and flipped-sentence claims. Another company's sentence called "contradicted" is reported separately, because the filing can legitimately contradict it.

## What this shows
- **The verbatim artifact is gone.** The "exact word match" baseline went from 97.5% to **56.8%** binary accuracy, with a 98.8% false alarm rate: it rejects almost every genuine claim once the wording changes. Its earlier strength was an artifact of the benchmark, and the benchmark no longer rewards it.
- **A word-overlap check never sees a contradiction** (0% contradicted recall in every setting).
- **Judges hold up, with a visible cost.** Binary accuracy falls about 1 to 2 points (to 96.8 to 97.7%), false alarms rise from 0.3 to 3% up to 4 to 6%, and contradiction precision falls from 98 to 100% to 93 to 95%. Contradicted recall stays 96 to 99%.
- **The judges are close.** The intervals (which resample only five companies) overlap heavily, so I would not rank them on this evidence.

## What this does NOT show
- **Selection effect.** 138 of 693 claims (20%) were dropped because the rewrite failed a check. Claims with many numbers failed most often, so the surviving set is probably somewhat easier.
- **The checks do not guarantee the meaning is unchanged.** They guarantee that numbers and direction survive. A cause, a segment name or a qualifier could still drift. No human has checked a sample of the rewrites.
- **Some "unsupported" claims are generic** ("Payment for revenue transactions is typically due within 30 days") and could be true of the target company in other words. Their label is noisy.
- **Contradiction precision of 93 to 95% means roughly 5 to 6 genuine claims per 243 were called contradicted** (a BLOCK in the pipeline). Their causes have not been examined yet.
- **Still easy in important ways:** the claim names the filing, the correct passage is retrieved within the top 5 for 99.7% of claims, and the contradictions are one-word flips.

## Follow-up
1. Read the false contradictions (genuine claims called contradicted) and find out why.
2. Hand-check 30 rewrites and 30 donor claims for label and meaning.
3. Drop or tighten generic donor sentences.
4. Rerun on calibration after choosing everything on dev.

## Test-set run log
| Date | Commit | Reason for running | Results file |
|---|---|---|---|
| none yet | | | |
