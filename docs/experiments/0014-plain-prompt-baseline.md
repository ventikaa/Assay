# 0014: against a plain prompt (fresh companies)

Same small model (Claude Haiku 5.5), same retrieved filing passages, one "is this supported?" prompt; no claim
extraction, fact book, part-by-part checking or decision rule.

| | wrong caught | correct flagged |
|---|---|---|
| text claims (999): Assay | 99.7% | 3.9% |
| text claims (999): plain prompt | 92.0% | 10.6% |
| number paragraphs (200): Assay | 100% (none passed) | 7.2% |
| number paragraphs (200): plain prompt | 100% | 100% (it rejected every paragraph) |

**Caveats.** The generated claims favour a strict part-by-part checker; the prompt was written once and not
tuned. The number result mostly shows that passage retrieval does not supply filed values, which is why the
fact book exists; it is not evidence that models cannot check numbers given the right table. The comparison on
real notes did not run (credits).
