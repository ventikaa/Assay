# 0009: strict vs reasoned judge prompt (dev only)

**Question.** Strict prompt over-flags faithful paraphrases (3.6% false alarms on dev). Does a
second "reasoned" prompt (accepts plain rewording and direct comparisons of stated numbers) fix
that without letting bad claims through?

**Setup.** Claude Haiku 5.5, decomposed checking, dev split only (1,085 claims), hard variant.
Test split untouched. VitaminC (600 claims) as an outside check. One prompt variant tried; no further tuning.

| | strict | reasoned |
|---|---|---|
| false alarm rate (dev) | 3.6% | 1.6% |
| bad-claim recall (dev) | 99.7% | 97.6% |
| unsupported-inference flagged | ~99.7% | 86.6% |
| VitaminC binary accuracy | 82.8% | 85.8% |
| VitaminC AUROC | 0.834 | 0.865 |

**Reading.** It is a trade, not a free win. Reasoned mode removes about 2 points of false alarms but
lets ~13% of unsupported inferences through, which is the error a validator exists to stop. It helps
outside the domain (VitaminC +3 points) because outside text is paraphrased more.

**Decision.** Production stays on the strict prompt (fail closed). Reasoned stays available as an
opt-in mode (`mode="reasoned"`) for users who prefer fewer false alarms; its miss rate is documented.
The conformal threshold is not re-chosen, since the production judge is unchanged.
