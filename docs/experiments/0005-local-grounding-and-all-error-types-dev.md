# EXP-005. Local grounding models against LLM judges, with all error types (dev)

- **Date:** 2026-12-01
- **Split:** dev (tuning split). Test untouched.
- **Data:** reworded prose claims (572) plus fabricated-fact and unsupported-inference claims (166, written by `google/gemini-3.1-flash-lite`, which is not a judge): **738 claims** in total. The extra claims passed checks that the invented names and figures appear nowhere in the target filing (fabrications), or that the original sentence is intact, no number is added and the added words are absent from the passage (inferences). {'fabricated_fact': 73, 'unsupported_inference': 1} claims failed those checks and were dropped.
- **Checkers:** word overlap (baseline); **HHEM-2.1-Open** (local, Apache-2.0, custom code read in full and pinned to revision `de9a5e6b...`); **`cross-encoder/nli-deberta-v3-base`** (local, Apache-2.0, three-way natural-language inference); three LLM judges.
- **Result files:** `results/prose/` (current), `results/prose_prompt1/` (judges with the first prompt).

| checker | binary acc. | bad-claim recall | false alarms | AUROC | fabricated flagged | inference flagged | other-company flagged | flipped called contradicted | cost / time (738 claims) |
|---|---|---|---|---|---|---|---|---|---|
| Word overlap, exact match | 66.0% | 100.0% | 97.7% | n/a | 100.0% | 100.0% | 100.0% | 0.0% | free, 1s |
| HHEM-2.1 (local), threshold 0.3 | 86.3% | 80.0% | 1.9% | 0.970 | 100.0% | 58.0% | 99.6% | 0.0% | free, 52s |
| HHEM-2.1 (local), threshold 0.5 | 89.2% | 85.4% | 3.9% | 0.970 | 100.0% | 73.1% | 100.0% | 0.0% | free, 1s |
| HHEM-2.1 (local), threshold 0.7 | 90.8% | 89.8% | 7.4% | 0.970 | 100.0% | 86.6% | 100.0% | 0.0% | free, 1s |
| NLI DeBERTa (local), threshold 0.5 | 99.2% | 99.0% | 0.4% | 1.000 | 100.0% | 100.0% | 98.8% | 96.7% | free, 314s |
| NLI DeBERTa (local), threshold 0.8 | 99.5% | 99.4% | 0.4% | 1.000 | 100.0% | 100.0% | 99.2% | 98.3% | free, 1s |
| GLM 5.3 Flash judge, first prompt | 93.1% | 90.0% | 1.2% | n/a | 100.0% | 60.5% | 99.6% | 100.0% | $0.005, 54s |
| Haiku 5.5 judge, first prompt | 88.5% | 83.0% | 1.2% | n/a | 100.0% | 31.1% | 100.0% | 98.3% | $0.022, 35s |
| GLM 5.3 Flash judge, tightened prompt | 97.4% | 100.0% | 7.4% | n/a | 100.0% | 100.0% | 100.0% | 98.3% | $0.019, 209s |
| DeepSeek V4 Flash judge, tightened prompt | 97.7% | 99.8% | 6.2% | n/a | 100.0% | 99.2% | 100.0% | 93.3% | $0.045, 189s |
| Haiku 5.5 judge, tightened prompt | 99.1% | 100.0% | 2.7% | n/a | 100.0% | 100.0% | 100.0% | 98.3% | $0.098, 152s |

*Times for cached runs show 1s. First-run local speed: HHEM about 1 second for 40 claims; NLI about 0.4 seconds per claim on this laptop's CPU. Local models cost nothing per call.*

## What this shows
- **The judges' first prompt had a blind spot, and it was the prompt.** It said "supported if the passages state what the claim says", so a true sentence followed by an unstated conclusion was passed. Only 31 to 60% of unsupported inferences were flagged. Telling the judge that *everything* the claim says, including any cause or conclusion, must be stated raised that to 99 to 100% and Haiku's binary accuracy from 88.5% to 99.1%. **This prompt was changed after seeing dev results**; it must be confirmed on calibration.
- **The stricter prompt has a price.** False alarms rose for the cheaper judges (GLM 1.2% to 7.4%, DeepSeek to 6.2%); Haiku stayed at 2.7%.
- **HHEM is good at "unrelated" and weak at "subtly wrong".** Its AUROC is 0.970 and it flags every fabrication and other-company claim, but it cannot say "contradicted", and a one-word flip barely moves its score (it flagged only 25 to 45% of flipped sentences, depending on threshold). Choosing a threshold trades false alarms for inference recall: 1.9% false alarms at 58% of inferences flagged, or 7.4% at 87%.
- **A small local NLI model matches or beats the LLM judges on this benchmark, at no cost per call:** 99.2 to 99.5% binary accuracy, 0.4% false alarms, AUROC 1.000, 97 to 98% of flipped sentences identified as contradictions.

## What this does NOT show
- **AUROC 1.000 is a warning as much as a result.** Every supported claim here is a reworded sentence from the filing, retrieval finds that sentence almost every time, and the unsupported claims are far from any filing sentence. A perfect score means the benchmark is easy, not that NLI is perfect. Expect a lower number on real agent text.
- **The NLI model over-uses "contradicted".** It labels 71% of other-company claims and 61% of unsupported inferences "contradicted" even though most are simply not stated. Its contradiction precision is 100% on supported and flipped claims, but on text that is merely unrelated it would send outputs to BLOCK where FLAG is right. Its "supported" decision is the trustworthy part.
- **The fabricated claims may be partly stylistic.** They were written by a model in a flowery press-release voice ("pleased to announce... landmark"), unlike filing text. A checker could be catching the style. All checkers flag 100%, which is consistent with that.
- **Inference and fabrication labels are checked by code, not by a person.** The checks make them very likely right, not certain.
- **Thresholds (HHEM, NLI) and the judge prompt were chosen on dev.** Calibration has not been generated for these claim types, so none of this is confirmed out of sample.
- **Intervals resample five companies**; they are wide and none of the top checkers can be ranked on this evidence.

## Follow-up
1. Generate and reword calibration prose, plus extras, and confirm the prompt and thresholds there.
2. Harder claims: do not name the filing, number swaps, multi-sentence evidence, fabrications in a plain filing style.
3. Hand-check about 30 inference and 30 fabricated claims.
4. Use the strongest cheap combination: NLI as the free first pass for "supported", an LLM judge for the rest.

## Test-set run log
| Date | Commit | Reason for running | Results file |
|---|---|---|---|
| none yet | | | |
