# Limitations

Write this as you go. Examples to fill with real findings:
- Where synthetic errors are easier than real ones
- Concepts or periods the resolver cannot handle
- Claim types that are unverifiable and how they are treated
- Conformal guarantee: assumptions and where they are likely violated
- Models and licenses that restrict use

## Findings from building the fact book (dev and calibration companies, alias table 2026-12-01.2)
- **Companies without a given line item are excluded for that metric.** For example, no gross profit for Exxon, Walmart, P&G, Netflix, Caterpillar and Warner Music; no operating income for Exxon and Nike. These are true absences, not alias failures.
- **Different tags with different meanings are not merged.** P&G and Caterpillar tag equity including minority owners' share, so they have `total_equity` but no `stockholders_equity`. Caterpillar's 10-K reports `ProfitLoss` (including minority share), so its net income is missing for recent years rather than taken from a proxy statement.
- **Companies with two revenue totals are excluded for those years.** Walmart (total revenues vs net sales) is ambiguous in all six years; Exxon in two.
- **Stock splits make per-share values look restated.** Walmart (2024) and Netflix (2025) have restated EPS in some years, so those years are excluded.
- **Cash including restricted cash is a different metric.** P&G changed from `CashAndCashEquivalentsAtCarryingValue` to a tag that includes restricted cash after 2019, so its cash is missing.
- **Overall:** 80% of dev and calibration metric-years resolve cleanly; the rest are excluded and counted, not guessed.

## The numeric verifier is exact by design, so this benchmark cannot show much about it
- The verifier compares a stated number to a filed number with the same rounding rule the generator used to label claims. Given correct extraction and correct trusted facts, it catches every injected numeric error by construction. A perfect score on the templated dev data therefore measures **plumbing** (extraction, entity matching, fact lookup), not intelligence.
- What the numeric path cannot do: judge claims that are not a dollar figure with a company, metric and year; judge a number whose right answer is not in the fact book (excluded years, unsupported companies); notice a *correct number attached to a misleading sentence*.
- The real tests of the design are harder text (paraphrases, other number formats, multi-sentence references, "up 12%" claims) and prose claims. Both are planned (Phase 3) and are not yet built.

## The hard benchmark variant (added 2026-12-01)
- **Still templated.** The hard text adds amount formats, hedges, FY25 and date phrases, two figures per sentence, follow-up sentences that omit the company and period, and filler sentences. It is varied but not natural language: sentence skeletons repeat, and real agent prose has more ways to say things. Paraphrase by a language model is the next step and would need its own label checks.
- **Hedge words do not change the rounding rule.** "About $416 billion" is labelled with the precision written ($416 billion, within half a billion), the same as without the hedge. A real reader might allow more slack for "about". This choice makes the benchmark stricter than a human reviewer might be.
- **Follow-up sentences inherit the period of the sentence before.** An instant figure ("total assets") after a full-year phrase ("in fiscal 2025") is read as the same fiscal year's year end. That is a reasonable reading, but it is a convention.
- **Dollar distractors are not included.** A filler sentence never contains a dollar amount, so the question of how to treat uncheckable dollar claims (for example a buyback announcement) is untested.
- **Dates resolve against our own fact book.** "The fiscal year ended January 3, 2021" resolves for J&J only because the fact book holds that period end. A year outside the six-year window gives NOT_FOUND (flag), not a guess.
