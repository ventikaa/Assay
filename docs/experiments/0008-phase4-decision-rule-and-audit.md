# EXP-008. Phase 4: the decision rule, a calibrated threshold, and the audit log

- **Date:** 2026-12-01
- **What was built:** the cascade checker (local model first, judge to confirm), conformal choice of the threshold, a combined validator, and a hash-chained audit log (`assay/verify/cascade.py`, `assay/core/conformal.py`, `assay/core/audit.py`, `assay/validator.py`).
- **Calibration data:** the hard prose set for the five calibration companies (1021 claims, 724 wrong ones; model-written fabrications excluded because their style gives them away). **No dev, outside or test data was used to choose the threshold.**
- **Result files:** `results/phase4/thresholds.json`, `results/phase4/demo_audit.jsonl`.

## The rule
A prose claim is PASSED only if the local model's support score is at least tau AND the judge (reading the claim part by part) says supported. Below tau the claim is "not backed" and flagged; the judge is not called, and nothing is called contradicted on the local model's say-so. A paragraph is BLOCKED if any claim is contradicted, FLAGGED if any claim is not backed, and PASSED only if all are.

## How tau was chosen (two steps, both on calibration only)
1. **Safety floor (conformal risk control).** The smallest tau for which the corrected share of calibration wrong claims passed is at most the target alpha. Result: **tau = 0.0 for alpha of 10%, 5% and 2%**. The Haiku judge alone already lets only 0.3% of wrong claims through, so the safety constraint does not bind and the local model is not needed for safety.
2. **Cost rule.** Among thresholds at or above the floor, take the largest one that adds at most 2 percentage points of false alarms over the judge alone. Passing is monotone in tau, so a larger tau can only lower the miss rate and the step-1 promise still holds. Result: **tau = 0.14**.

## Result at tau = 0.14, alpha = 5%
| data | claims | wrong claims | wrong claims passed | genuine claims not passed | sent to the judge |
|---|---|---|---|---|---|
| calibration | 1021 | 724 | 0.3% | 8.1% | 35.1% |
| dev (hard) | 1046 | 739 | 0.1% | 3.6% | 37.0% |
| VitaminC | 600 | 400 | 2.5% | 60.0% | 21.8% |
| WikiBio | 1908 | 1392 | 0.1% | 78.9% | 9.1% |

- **In-domain the promise holds with a wide margin**: 0.3% of wrong calibration claims and 0.1% of wrong dev claims pass, against a 5% target.
- **It costs about a third of judge-only checking**: the judge reads only about 35 to 37% of claims; the rest are cleared by the free local model.
- **Out of domain the miss rate stays low, and the system becomes nearly useless instead.** On VitaminC 2.5% of wrong claims pass (just above a 2% target, so that stricter promise would be broken), but **60% of genuinely correct claims are flagged**; on WikiBio 0.1% pass and **79% of correct claims are flagged**. The guarantee covers only wrong claims passed, not false alarms, and false alarms are where it fails to transfer.

## End-to-end demonstration on real model-written notes
`python -m assay.demo --notes 8` ran the full validator on 8 of the 60 notes: all 8 were BLOCKED, each with at least one dollar figure contradicted by the filings, for example Apple's fiscal 2025 revenue stated as $412.5 billion (filed $416.2 billion), Exxon's fiscal 2024 revenue matching its fiscal 2023 value, and Netflix 2024 stated as $38.89 billion (filed $39.0 billion, a near miss that is still wrong at the precision written). The judge was needed for 7% of prose sentences. The audit log verified (8 entries), and editing entry 0 in a copy was detected at entry 0.

## Audit log: what it does and does not protect
- Detected: a changed verdict, a deleted entry, a reordered or inserted entry (each breaks the hash chain at a named entry).
- Detected only if the latest hash was stored elsewhere: entries cut off the END of the log.
- Not prevented: someone who can rewrite the whole file can rebuild a consistent chain. Store the head hash somewhere the writer cannot change, and use write-once storage in real use.
- The raw text is not stored, only its SHA-256.

## What this does NOT show
- **The guarantee is conditional.** It holds for wrong claims that look like the calibration claims: edits of filing sentences for large US companies. A real agent's errors, other kinds of text, or a different mix of error types can break it.
- **It says nothing about false alarms**, which were 8% on calibration and large outside the domain.
- **The judge does the safety work.** With a weaker judge the floor would rise and the local model would matter for safety too. Only Haiku was tested as the production judge.
- **No test-set run yet.** Everything here uses calibration, dev and outside data.
- **No human has reviewed the real-notes verdicts yet**, so "all 8 blocked" is descriptive.

## Test-set run log
| Date | Commit | Reason for running | Results file |
|---|---|---|---|
| none yet | | | |
