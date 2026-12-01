# 0003. Freeze the alias table and resolver rules

- **Date:** 2026-12-01
- **Status:** accepted (Avi approved)

## Context
Decision 0002 says the alias table and resolver must not be shaped by test companies. The table was built looking only at dev and calibration companies (coverage report 2026-12-01), and its findings are in `docs/LIMITATIONS.md`.

## Decision
Freeze:
- **Alias table version `2026-12-01.2`** (`assay/bench/metrics.py`): the 11 metrics, their candidate concepts and priority order, units, and anchor concepts. Fingerprint recorded in `bench/alias_table.lock`; `tests/unit/test_alias_freeze.py` fails if the table changes.
- **Resolver rules** (`assay/bench/factbook.py`, `periods.py`): only 10-K forms count as evidence; the same value across filings is fine; different values across 10-Ks = restated; disagreeing concepts = ambiguous; no value = missing; only OK rows carry a value; fiscal years are named from the period end date. These are documented here rather than fingerprinted, so changes to them also need a decision record.

## Applying it to test companies
Test companies are resolved **once**, with the frozen table, when the benchmark is generated. Whatever fails to resolve there is reported in the failure analysis. It is not fixed.

## Not added, on purpose
- A "cash including restricted cash" metric (would rescue P&G's cash).
- A Walmart-specific revenue rule.
Both would be fitting to individual companies. They are listed in `docs/ROADMAP.md` instead.

## If a change is ever needed
1. Bump `ALIAS_TABLE_VERSION`.
2. Write a new decision record giving the reason.
3. Log it as a deviation in the experiment log, and state in the write-up that the change was made after the freeze and why.
4. Regenerate `bench/alias_table.lock`.
Any change made after test results have been seen must be disclosed.
