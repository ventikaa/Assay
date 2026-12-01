# 0002. Benchmark companies and splits

- **Date:** 2026-11-30
- **Status:** accepted (Avi approved the split)

## Context
The benchmark needs real filings from companies with varied sectors and fiscal-year patterns. Splits must support two things: honest tuning (dev), and a conformal threshold that holds on held-out data (calibration vs test look alike).

## Decision
Split **by company**, stratified by sector and fiscal-year type. Ticker-to-filer mapping and fiscal year ends are to be confirmed from the SEC's own data (see `bench/companies.json`).

| Split | Companies | Non-calendar fiscal year |
|---|---|---|
| Dev (5) | AAPL, XOM, WMT, PG, NFLX | 3 of 5 |
| Calibration (5) | MSFT, CAT, NKE, TTWO, WMG | 4 of 5 |
| Test (5) | NVDA, AMZN, DIS, SBUX, JNJ | 3 of 5 |
| Stress (separate, not used for thresholds) | TKO | thin history (about two years) |

Three fiscal years per company if available.

## Rules
1. The tag-alias table and resolver are built using dev companies, then calibration. They are **not changed after test results are seen**. Failures on test companies go in the failure analysis.
2. Test results are produced once at the end of Sunday Dec 6; every later test run is logged with a reason in `docs/experiments/`.
3. Confidence intervals resample **by company** (cluster bootstrap), and per-company results are reported next to the average.
4. TKO is reported separately as a stress set.

## Excluded on purpose
- Nintendo and Spotify: foreign filers (Japan system; 20-F with IFRS, as far as I know), a different pipeline.
- Rockstar Games and WWE: no separate filings. Take-Two (TTWO) and TKO stand in.
- Costco: dropped as a near-duplicate of Walmart for fiscal-year coverage.
- Banks and insurers: different XBRL concepts. Named as a limitation.

## Consequences
Five test companies is a small sample; results will have wide uncertainty and must be reported that way.

## Confirmed against the SEC on 2026-11-30 (`bench/companies.json`)
- All 16 companies are 10-K filers (no 20-F), with fiscal year ends matching the plan: calendar (XOM, NFLX, CAT, AMZN, TKO), January (WMT, NVDA), March (TTWO), May (NKE), June (PG, MSFT), September/early October (AAPL, WMG, SBUX, DIS), and JNJ's 52/53-week year ending around Jan 3.
- **XOM needs a CIK override.** In 2026 Exxon reorganised under a new holding company. The ticker XOM now maps to CIK 0002115436 (ExxonMobil Holdings Corp), which has no 10-K yet. The filing history is under the old identifier, CIK 0000034088 (EXXON MOBIL CORP), whose latest 10-K is for fiscal 2025. We use 0000034088. This is a real example of the entity-resolution problem the benchmark should test.
- The annual-form counts in `companies.json` only cover the SEC's "recent" window (about 1,000 filings), so they understate history for frequent filers. Full history comes from the XBRL facts files.
