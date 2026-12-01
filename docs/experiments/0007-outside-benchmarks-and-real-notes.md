# EXP-007. Outside benchmarks and real model-written notes (dev settings, nothing retuned)

- **Date:** 2026-12-01
- **Purpose:** every number so far came from data I built and tuned on. This run uses data I did not build, with **thresholds and prompts fixed from dev before looking at any result** (HHEM 0.7, NLI 0.8, Haiku and GLM with the tightened prompt). Nothing was retuned afterwards.
- **Outside datasets (open, CC-BY-SA 3.0):** VitaminC (600 test claims, 200 per label, each with one Wikipedia sentence) and the SelfCheckGPT WikiBio set (1,908 sentences written by a model about real people, labelled by people against the person's Wikipedia paragraph). LLM-AggreFact was not used: it is gated behind account terms and a token.
- **Result files:** `results/external/` (no outside text is stored in them), `bench/real/`.

## 1. VitaminC: claims that differ from the truth by a minimal edit
A "never supported" guesser scores 66.7% on supported-vs-not here (one third of claims are supported) and a three-way guesser scores 33%.

| checker | binary acc. (supported vs not) | three-way acc. | AUROC | recall: supported / refuted / not enough info |
|---|---|---|---|---|
| HHEM-2.1 (local, threshold 0.7) | 76.7% | 48.8% | 0.830 | 55% / 0% / 92% |
| NLI DeBERTa (local, threshold 0.8) | 77.0% | 58.7% | 0.792 | 45% / 62% / 68% |
| Haiku 5.5 judge | 82.8% | 66.7% | 0.834 | 58% / 60% / 82% |
| GLM 5.3 Flash judge | 85.5% | 69.8% | 0.864 | 66% / 59% / 85% |

- **Far below my own hard set.** The local NLI model scored 95% there and 77% here, which is only about 10 points above the trivial guesser. HHEM is similar. The judges do better (83 to 86%) but still miss a lot.
- **Judges reject too many true claims** (supported recall 58 to 66%). The tightened prompt ("everything must be stated") was built for my synthetic data and is too strict for VitaminC claims that need a small inference, such as comparing numbers.
- **HHEM cannot say "refuted"** (0% recall for that class) by design.

## 2. WikiBio: real model errors against the real source paragraph
Of 1,908 sentences, 761 are major errors, 631 minor, 516 accurate. Base rates: 40% for "major", 73% for "any inaccuracy". AUROC 0.5 is chance.

| checker | major vs rest: AUC-PR | AUROC | any inaccuracy vs accurate: AUC-PR | AUROC | flagging at the fixed threshold |
|---|---|---|---|---|---|
| HHEM-2.1 (local, threshold 0.7) | 0.748 | 0.810 | 0.891 | 0.786 | precision 0.805, recall 0.986 |
| NLI DeBERTa (local, threshold 0.8) | 0.612 | 0.726 | 0.842 | 0.702 | precision 0.776, recall 0.984 |
| Haiku 5.5 judge | 0.447 | 0.579 | 0.881 | 0.758 | precision 0.796, recall 0.999 |
| GLM 5.3 Flash judge | 0.433 | 0.555 | 0.867 | 0.718 | precision 0.788, recall 0.999 |

- **The local models separate real hallucinations only moderately** (AUROC about 0.7 to 0.8), against 95%+ accuracy on synthetic edits. HHEM beats NLI here.
- **The judges flag almost every sentence** (recall about 100%, precision roughly equal to the base rate): the strict prompt rejects any sentence the one-paragraph reference does not state in full. A binary judge also has no continuous score, so its AUROC mostly reflects the 0/1 verdict.
- These numbers are not comparable to the SelfCheckGPT paper's: they compare each sentence to the reference paragraph instead of to sampled alternative generations.

## 3. Real notes written from memory (60 notes about the dev companies, by `google/gemini-3.1-flash-lite`)
Not yet human-reviewed, so this is **descriptive, not a measured accuracy**.

- **Dollar figures:** 206 extracted; {'contradicted': 146, 'not_found': 55, 'supported': 5}. Of the contradicted ones: {'incorrect_number': 129, 'temporal_error': 17}. Only 5 figures matched the filings. Example: Apple's fiscal 2025 revenue written as $412.5 billion (filed: $416.2 billion).
- **Prose:** 358 sentences; 5 passed the local model, and the judge confirmed none, so the pipeline backed 0 of 358.
- **All 60 notes were blocked.**
- **What this does and does not mean.** A model writing from memory usually gets exact figures wrong and writes generic prose a filing does not state, so heavy flagging is plausible. But "flags everything" is also what an over-strict checker does. Telling the two apart needs the human review sheet (`bench/real/review_dev.md`, 25 figures and 30 sentences).
- **The first run showed a bug:** NLI's "contradicted" label fires on merely unrelated text, so 168 sentences were reported as contradicted. The cascade now trusts NLI only for "supported".

## What this tells me
1. **My synthetic numbers overstate real-world performance.** The 95 to 99% scores came from edits of true sentences. On outside data the same settings give 77 to 86% (VitaminC) and AUROC 0.7 to 0.8 (WikiBio).
2. **The settings are not portable.** A prompt and thresholds tuned for filings are too strict elsewhere. A product would need calibration per domain, which is what Phase 4's conformal thresholds are for.
3. **The honest headline is the harness and the failure analysis**, not an accuracy figure.

## Limits of this evidence
- VitaminC and WikiBio are Wikipedia text, not filings: they test the checkers, not the financial pipeline.
- 600 VitaminC claims and one WikiBio test set; no repeats, no intervals.
- The real-notes result has no human grading yet.

## Follow-up
1. Review `bench/real/review_dev.md` (about 20 minutes) and record agreement.
2. Phase 4: calibrate the decision threshold for the domain, and decide how strict the judge prompt should be.
3. Optionally run LLM-AggreFact if you accept its terms and provide a token.

## Test-set run log
| Date | Commit | Reason for running | Results file |
|---|---|---|---|
| none yet | | | |
