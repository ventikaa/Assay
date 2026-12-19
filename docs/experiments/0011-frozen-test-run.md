# 0011: frozen run on the test companies (NVDA, AMZN, DIS, SBUX, JNJ)

**Written before the run (2026-12-01).** Nothing below is tuned on these companies.

Frozen settings:
- Numeric: extractor and verifier as in the final dev/calibration runs; alias table lock unchanged
  (bench/alias_table.lock, fingerprint test passes).
- Prose: NLI (nli-deberta-v3-base, threshold 0.8) then judge Claude Haiku 5.5, strict prompt, decomposed;
  cascade tau = 0.14 (results/phase4/thresholds.json, alpha 5%, chosen on calibration only).
- Benchmarks generated with the same code and seeds as dev/calibration; one run, results reported whatever they are.

Promise being tested: miss rate on wrong claims <= 5% (conformal, average guarantee, exchangeability assumed).
Also reported: false alarm rate, share sent to judge, per-class and per-company results, and any alias-table gaps
on the new companies (reported as gaps, not fixed before the run).

## Results
Run on 2026-12-01, once, settings as above. Test companies: NVDA, AMZN, DIS, SBUX, JNJ.
Data: 200 numeric outputs (838 claims, 154 wrong); 1,048 prose claims (1,003 in the cascade evaluation; the
45 style-leaky plain fabrications are excluded from the headline, as on dev). Cost about $0.25.

**Numbers (95% intervals are company-clustered where shown in the result files).**

| measure | test | calibration | dev |
|---|---|---|---|
| numeric: wrong claims caught | 98.7% (97.4-100.0) | n/a | see 0001 |
| numeric: precision / false contradictions | 100% / 0.0% | n/a | n/a |
| numeric: clean outputs falsely flagged | 0.0% | n/a | n/a |
| prose cascade (tau 0.14): wrong claims passed | 0.0% (promise: at most 5%) | 0.28% | 0.14% |
| prose cascade: genuine claims not passed | 7.5% | 8.1% | 3.6% |
| prose cascade: share sent to the judge | 36.9% | 35.1% | 37.0% |
| judge alone (Haiku, strict, decomposed): false alarms | 6.2% (2.7-10.0) | n/a | 3.6% |

**Reading.**
- The calibrated promise held on companies it never saw: no wrong prose claim was passed (697 wrong).
- Numeric checking transferred: 98.7% of wrong numbers caught, no false contradictions. Misses: one
  number_perturb and one self_contradict claim.
- False alarms on genuine claims are higher than on dev (7.5% vs 3.6%) and close to calibration. Expect roughly
  4-8% of correct prose claims to be flagged for review, not 3.6%.
- The synthetic benchmark remains easier than real writing (see 0007: VitaminC and WikiBio). This run does not
  change that.

**Not shown.** Real model-written notes on the test companies were not run. The guarantee is an average over
exchangeable claims; a different mix of errors is not covered.
