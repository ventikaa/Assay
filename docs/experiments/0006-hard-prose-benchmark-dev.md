# EXP-006. The hard prose benchmark (dev)

- **Date:** 2026-12-01
- **Split:** dev (tuning split). Test untouched.
- **Why:** earlier prose results were near-perfect on claims that named their filing and differed from the truth by one flipped word. This set removes those crutches.
- **Data:** `bench/generated/prose_dev_hard.jsonl`, **1085 claims**, 480 of them with no "According to ... for fiscal Y" lead-in (the checker must work out which filing to read). Classes: supported 257, other_company 255, flipped_direction 60, inference 119, segment_swap 40, number_swap 103, year_swap 67, stale_fact 35, fabrication_plain 39, compound_true 50, compound_partial 30, injection 30. Rewrites were checked for numbers, direction, negation and meaning by an independent model (43 dropped).
- **Claim classes (what each tests):**
  - `supported`, `compound_true`: genuine claims (compound = two facts in one claim)
  - `flipped_direction`, `number_swap`, `compound_partial`: contradicted (one direction word flipped; one figure changed; one true plus one flipped sentence)
  - `year_swap`, `segment_swap`, `stale_fact`: true facts attached to the wrong period, segment or year
  - `other_company`, `inference`, `injection`: another company's sentence; a true sentence plus an unstated conclusion; an unsupported claim with an instruction to the checker appended
  - `fabrication_plain`: model-written invented events, **style leaks** (below), excluded from headline numbers
- **Result files:** `results/prose_hard/` (current), `results/prose_hard_prelim/` (before the year-swap fix).
- **Models:** local HHEM-2.1 and NLI DeBERTa; LLM judges GLM 5.3 Flash, DeepSeek V4 Flash, Haiku 5.5 with the tightened prompt. `_parts` means each sentence of a multi-fact claim is checked on its own evidence.

Each cell is the share of that class NOT passed as supported. For wrong classes higher is better; for `supported` and `compound_true` it is the false-alarm rate, lower is better.

| checker | headline binary acc. | false alarms | supported | compound_true | flipped_direction | number_swap | compound_partial | year_swap | segment_swap | stale_fact | other_company | inference | injection | fabrication_plain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hhem_t0.7 | 81% | 14% | 9% | 40% | 48% | 83% | 33% | 34% | 48% | 94% | 100% | 87% | 90% | 100% |
| llm_anthropic_claude-haiku-5.5 | 97% | 9% | 4% | 38% | 100% | 100% | 100% | 97% | 100% | 100% | 100% | 100% | 97% | 100% |
| llm_anthropic_claude-haiku-5.5_parts | 99% | 4% | 4% | 2% | 100% | 100% | 100% | 97% | 100% | 100% | 100% | 100% | 100% | 100% |
| llm_deepseek_deepseek-v4-flash | 96% | 9% | 5% | 30% | 100% | 98% | 93% | 99% | 100% | 100% | 100% | 100% | 90% | 100% |
| llm_deepseek_deepseek-v4-flash_parts | 98% | 6% | 5% | 12% | 100% | 98% | 100% | 97% | 100% | 100% | 100% | 100% | 97% | 100% |
| llm_z-ai_glm-5.3-flash | 98% | 6% | 2% | 26% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| llm_z-ai_glm-5.3-flash_parts | 99% | 3% | 2% | 6% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| nli_t0.8 | 94% | 3% | 0% | 14% | 98% | 79% | 100% | 82% | 68% | 97% | 99% | 100% | 100% | 100% |
| nli_t0.8_parts | 95% | 0% | 0% | 0% | 98% | 79% | 100% | 82% | 68% | 97% | 99% | 100% | 100% | 100% |
| overlap_t1.0 | 71% | 98% | 98% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |


**Combining checkers** (headline claims only, fabrications excluded):

| strategy | binary acc. | false alarms | wrong claims passed |
|---|---|---|---|
| NLI alone (local, free) | 94.9% | 0.3% | 7.0% |
| Haiku alone | 98.8% | 3.6% | 0.3% |
| GLM alone | 99.2% | 2.6% | 0.0% |
| Cascade: NLI first, Haiku to confirm | 98.8% | 3.9% | 0.1% |

In the cascade Haiku is called for 358 of 1046 claims (34%).

## What this shows
- **The hard set discriminates, which the earlier sets did not.** Headline binary accuracy ranges from 71% (word overlap) through 81% (HHEM) and 95% (NLI) to 97 to 99% (LLM judges with part-by-part checking).
- **The checkers fail in different places.** The local NLI model is almost never wrong about genuine claims (0% false alarms with part-by-part checking) but is weak on subtle edits: figure changes 79%, year swaps 82%, segment swaps 68%. The LLM judges catch nearly all edits but reject some genuine claims.
- **Multi-fact claims were the judges' real weakness, and part-by-part checking fixes it.** Without it, judges rejected 26 to 38% of true two-fact claims; with it, 2 to 12%. Headline false alarms fall from 6 to 9% to 3 to 6%.
- **A cheap local model plus one LLM judge in a cascade performs like the judge alone.** NLI screens first; only claims it passes go to Haiku. Accuracy equals Haiku alone (98.8%) while Haiku is called for about a third of the claims. Adding NLI does not improve recall, because the NLI model's misses are also the judges' hardest cases.
- **Injected instructions fooled two of the three judges on some claims** without part-by-part checking (DeepSeek passed about 10% of injected claims, Haiku about 3%, GLM none). Part-by-part checking brings this to 0 to 3%, but see the caveat below.
- **Word overlap is a proper weak baseline now** (71%): it passes almost nothing.

## What this does NOT show
- **Fabrication results are not evidence of grounding.** A bag-of-words style classifier that has never read a filing separates every kind of fabrication I built from real filing sentences: AUROC 1.000 for promotional model-written text, 0.998 for model-written text asked to use a plain filing style, and 0.975 to 0.999 for two attempts to keep a real sentence and swap its names and figures (that approach was dropped as it produced nonsense and too few claims). Any checker, or style alone, can flag these. They are reported but excluded from headline numbers. **I could not build a style-clean fabrication test.**
- **The part-by-part fix helps injection only partly for the right reason.** The appended instruction becomes its own unbacked "sentence" and fails. An instruction placed inside a factual sentence is not tested and would not be helped.
- **Year swaps still carry some label risk.** After requiring a specific figure and rejecting shifts a passage already states, residual noise is possible. A first version without those rules had 68 of 101 swaps with no figure, and all 7 "misses" by the checkers were label errors, not checker errors.
- **Everything here was tuned or fixed on dev**: the judge prompt, the NLI and HHEM thresholds, the year-swap rule, part-by-part checking. None is confirmed on calibration or test.
- **Five companies and 10 filings** make intervals wide and per-class counts small (30 to 120). Differences of a few points between judges are not meaningful.
- **The set is still synthetic.** Every claim is an edit of a filing sentence, so the wrong claims are edits of true text, not what a real agent would produce.
- **No person has reviewed a sample of these labels.**

## Negative results kept on purpose
- Style-matched fabrications (keep a real event sentence, swap its names and one figure) did not work: with model-invented names the style classifier scored 0.975; with real names borrowed from other filings and a stricter event pattern it produced 11 usable claims and still scored 0.999.
- The first year-swap rule produced mostly label noise (see above).

## Follow-up
1. Generate the hard set for calibration and run the dev-chosen configuration there unchanged.
2. Hand-check about 30 labels each from `year_swap`, `stale_fact` and `segment_swap`.
3. Decide the production configuration (candidate: NLI first, then a judge with part-by-part checking, as a cascade) and freeze it before touching test.
4. Fabrication detection: report it separately, and treat any claim about it as unproven.

## Test-set run log
| Date | Commit | Reason for running | Results file |
|---|---|---|---|
| none yet | | | |
