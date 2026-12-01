# Data notes (datasheet for the benchmark)

- **Sources:** SEC EDGAR XBRL company facts and 10-K filings (public). Contact string used in requests is a personal one.
- **Companies / years / metrics:**
- **How outputs were generated:** templates plus LLM paraphrase (models, versions, dates)
- **Error operators:** list with definitions
- **Splits:** how, by what key, sizes, hash
- **Known label noise:** measured on the gold set (rate, how measured)
- **Known gaps / what this benchmark cannot tell you:**
- **Licenses and attribution:** SEC data terms, each model and library, each external benchmark used


## Filled in 2026-12-01 (dev and calibration generated; test not yet)
- **Companies and splits:** decision 0002. Alias table frozen: decision 0003 (version 2026-12-01.2).
- **How outputs are made:** structured claims first (company, metric, fiscal year, trusted value, stated precision), then rendered from sentence templates with exact spans. No language model is used for generation so far, so labels and spans are exact. Each output has 3 to 5 claims about one company and one fiscal year.
- **Error operators (4 so far):** number_perturb (small 2-5%, medium 5-15%, large 15-50%), scale_error (x or / 1000; x or / 10 for per-share), period_shift (another fiscal year's number under this year's name), entity_swap (another company's number for the same metric and year). Each is checked to land outside the rounding interval around the true value.
- **Not yet implemented:** fabricated events, unsupported inference, contradiction of text, internal inconsistency, derived-number errors (growth, margins). These need prose evidence and the textual path (Phase 3).
- **Label rule:** a claim is correct if the stated number lies within half a rounding unit of the true value. Labels are recomputed from the numbers by `validate_output`; the generator fails if any disagree.
- **Excluded values:** losses and amounts under $1 million (not rendered in dollars); restated, ambiguous and missing periods (see LIMITATIONS.md).
- **Source for each true value:** the latest 10-K that reports that period, recorded as an accession number per claim.
- **Known label noise:** not yet measured. Next step: hand-check `bench/gold/dev_spotcheck.md` (30 outputs) and record the failure rate here.
- **Reproducibility:** each split has a `.meta.json` with seed, counts, alias-table fingerprint and the SHA-256 of the data file.


## Label-noise check on the dev hand-check sample (2026-12-01)
- **Automated cross-check against the filings** (`assay.bench.crosscheck`): for the 30 sampled outputs (113 claims, 18 filings), each trusted value was re-read from the filing's own inline-XBRL document (the figure the company printed, with its period and scale). **113 of 113 matched exactly; 0 mismatches; 0 not found.**
- **Printed-row label heuristic:** the row text contained a word expected for the metric in 109 of 113 claims. The 4 misses were inspected: two are segment-table rows for P&G total assets (the value is the consolidated total), one is Exxon's "assuming dilution" (heuristic looked for "diluted"), one is Netflix's statement-of-equity row ("Balances as of December 31, 2022"). These look like heuristic misses, not data errors, but a person should confirm them.
- **What this does and does not show:** the values are the numbers the companies tagged and printed for those periods. It does not prove the *metric choice* is semantically right in every case (for example that a tag called OperatingIncomeLoss is what an analyst calls operating income). The human spot-check remains for that.
- **Labels re-derived** with independent code for all 113 claims: no disagreements.
- Not yet done: a human pass over the sheet, and a larger sample (calibration and later test).
- **Human row check (2026-12-01):** Avi reviewed the 21-row table in `bench/gold/dev_rowcheck.md` (printed line item versus our metric name) and reported no problems. The three rows that looked unusual to the reviewer's assistant were: Apple "Gross margin" for gross profit (different wording, same item), Apple equity read from a "beginning balances" row of the statement of changes in equity (value is the correct year-end equity), and segment-table rows for total assets (value is the consolidated total). This is a review of 21 of 113 sampled claims, not of all of them.
- **Status of ground truth for dev:** values verified against filings for the 113-claim sample (113 of 113), labels re-derived independently (0 disagreements), line items reviewed by a person on 21 claims (no problems reported). Calibration has not been cross-checked yet.

## Hard variant (2026-12-01)
- Files: `bench/generated/dev_hard.jsonl` (200 outputs) and `calibration_hard.jsonl` (300 outputs), each with a `.meta.json` (seed 7). Same facts, same four error operators, same exact labels as the easy variant.
- Features recorded per output: `alt_format`, `hedge`, `short_year`, `date_period`, `compound` (two figures in one sentence), `elliptical` (follow-up sentences omit company and period), `distractor` (filler without dollar amounts). Evaluation breaks results down by feature.
- Each claim also records `period_text`, the period phrase as written or inherited, so a scripted perfect extractor can be tested.
- Test and stress splits are not generated in the hard variant yet.
- The easy variant stays as a regression set.
