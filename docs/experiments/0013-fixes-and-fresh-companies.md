# 0013: two fixes, then one run on fresh companies

## Fixes (developed on dev data only)
1. No local pre-filter on text: every sentence goes to the judge.
2. Before a figure is called wrong, a scope question: company total, change, part or other measure. Only a
   total stays "contradicted"; the rest become "not found" and the sentence is read against the filing text.
3. Bug found while checking: the scope question returned empty answers at a 100-token limit; now 600.

Dev, after fixes: figure contradictions on the 40 grounded notes 43 -> 5; sentences backed 45/226 -> 120/214
(the two runs split sentences differently). Numeric dev benchmark: recall 99.3%, 0 false contradictions.
Calibration with no filter: miss 0.28%, false alarms 6.4% (was 8.1%).

## Pre-registration (written before any fresh-company data was generated, 2026-12-03)
Fresh companies: KO, MCD, INTC, HD, PFE. Not used anywhere before. Alias table stays frozen.
Run once. Targets (our own bars, not an industry standard):
- catch at least 90% of wrong claims;
- wrongly flag at most 15% of correct claims.
Measured on: (a) generated numeric benchmark, (b) generated prose benchmark, (c) 40 notes written from filing
passages by Gemini 3.1 Flash Lite and Mistral Small. For (c) there is no human key: Claude Sonnet 5.5,
shown the passages the writer was given, labels each sentence. That is a proxy, not ground truth.
Baseline (experiment 0014): one plain prompt to Claude Haiku 5.5 with retrieved passages, no other machinery.

## Results
One run, 2026-12-03, on KO, MCD, INTC, HD, PFE.

| measure | result | target | met? |
|---|---|---|---|
| numbers: wrong figures called contradicted (162) | 85.2% (95% CI 76.8-93.5) | >= 90% | **no** |
| numbers: false contradictions | 0.2% | | |
| numbers: paragraphs with an error that were passed | 0 | | |
| numbers: clean paragraphs flagged | 7.2% | <= 15% | yes |
| text: wrong claims caught (715) | 99.7% | >= 90% | yes |
| text: correct claims flagged (284) | 3.9% | <= 15% | yes |
| 40 real notes: against proxy labels | **not measured** (model credits ran out) | both | unknown |

**Why numbers missed the target.** On 21 of 200 paragraphs the extractor model returned no readable answer, even
after a retry. That accounts for 23 of the 24 missed wrong figures. They were flagged, not passed. Of the wrong
figures that were extracted, 138 of 139 were contradicted. Not fixed here: any fix is after the fact.

**Real notes, what can be said.** 1 note passed, 30 flagged, 9 blocked. 8 figure findings were "contradicted";
by the assistant's reading 7 are false alarms from one cause: Home Depot calls the year ending early 2026
"fiscal 2025", while our fact book names years by the end date.

**Filing parser gap.** No section headings were recognised in the McDonald's and Intel filings.
