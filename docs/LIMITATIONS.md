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

## The prose benchmark (added 2026-12-01)
- **Verbatim supported claims.** A supported claim is an unchanged sentence from the filing, so a rule that demands an exact word match scores well for the wrong reason. Paraphrasing is the planned fix.
- **One kind of contradiction.** Contradicted claims differ from a true sentence by exactly one flipped direction word ("increased" to "decreased"). Real contradictions (a different number, a different cause, a missing qualifier) are not covered.
- **"Unsupported" means "from another company's filing".** Such a claim can also be contradicted by what the target filing says on the same topic, or occasionally be true in different words. Scoring accepts "not found" or "contradicted" as a catch. Label noise is unmeasured.
- **Claims name the filing** ("According to X's annual report for fiscal Y: ..."). That makes evidence selection easy. Real agent text often does not say which document it relies on.
- **Uneven coverage.** Few sentences qualify for a clean flip at Apple and Netflix, so contradiction results rest mostly on Exxon, Walmart and P&G.
- **Prose claims bypass extraction.** They are fed straight to the checkers; the extractor in the main pipeline still extracts only dollar claims.

## Paraphrased prose claims (added 2026-12-01)
- **Checks protect numbers and direction, not everything.** A rewrite passes if every number survives, the direction word's group is unchanged, it is one sentence of similar length and it is clearly reworded. Drifting causes, segments or qualifiers would not be caught. A person should check a sample.
- **20% of claims fail the checks and are dropped**, mostly those with many numbers. The remaining set is probably easier than the original.
- **One rewriting model.** All rewrites come from a single model, so its habits (for example turning "decreased" into "a decrease of") appear throughout the reworded set.
- **Two-label scoring.** "Supported vs not supported" is the main accuracy. Contradiction precision is measured only on supported and flipped claims, because other-company claims may legitimately be contradicted by the filing.

## Update after the label fixes (2026-12-01)
These replace the earlier prose and paraphrase notes where they conflict.
- **Rewrites are checked for numbers, direction, negation, and by an independent model for equivalence.** That removes the meaning drift found in the first rewrite pass, but the equivalence check is one model's opinion and no person has reviewed a sample.
- **14% of claims fail the checks and are dropped.** Measured: the dropped claims were not harder for judges in their original wording, so the surviving set is not easier on that evidence.
- **Other-company ("unsupported") claims are provable:** each has a specific figure the target filing never mentions. They can still be contradicted by what the filing says on the topic, so scoring accepts "not found" or "contradicted" as catching them.
- **Four genuine claims are still called contradicted by some judges.** Undiagnosed; likely judge noise on multi-year "respectively" sentences.
- **Calibration is not yet reworded; test is not generated.**


## Added with the fabricated, inference and consistency work (2026-12-01)
- **Fabricated and inference claims are model-written.** They come from Gemini Flash-Lite under code checks. The fabrications are in a promotional voice unlike a filing, so checkers may be catching style. Labels are checked by code, not by a person.
- **Unsupported inferences are caught well only with a strict judge prompt**, and that prompt was tuned on dev after the first prompt failed (31 to 60% flagged). The stricter prompt raises false alarms for cheaper judges.
- **Local models:** HHEM is binary and nearly blind to one-word flips; the NLI model over-labels unrelated text "contradicted" (about 70% of other-company claims). Thresholds were chosen on dev.
- **Internal inconsistency covers one pattern:** two stated amounts for the same company, metric and year. It does not cover arithmetic relations (parts versus totals) or growth rates versus stated values. It flags both sides of a conflict (it cannot tell which is wrong), so the correct side is flagged too by design.
- **One miss in 29:** a restatement whose period was written as "for the period" after an "as of" date, where the extractor did not carry the period over correctly.

## The hard prose benchmark (added 2026-12-01)
- **No style-clean fabrication test exists.** Every fabrication I built is separable from real filing text by a bag-of-words classifier (AUROC 0.975 to 1.000). Fabrication detection scores therefore do not show a checker can ground claims; they are reported separately and excluded from headline numbers.
- **Wrong claims are edits of true sentences** (a changed figure, shifted years, a swapped segment name, an appended conclusion). Real agent errors may look different.
- **Part-by-part checking is not an injection defence.** It handles an instruction that sits in its own sentence. An instruction embedded inside a factual sentence is untested.
- **Label noise can remain in `year_swap`, `stale_fact` and `segment_swap`**, and no person has reviewed a sample.
- **Dev-tuned settings** (judge prompt, thresholds, year-swap rule, decomposition) are unconfirmed on calibration or test.
- **Small counts:** 30 to 120 claims per class, five companies, ten filings.

## What the outside evidence showed (2026-12-01, EXP-007)
- **Synthetic scores overstate real performance.** The same settings that gave 95 to 99% on my hard set gave 77 to 86% on VitaminC and AUROC 0.7 to 0.8 on WikiBio.
- **The tightened judge prompt is domain-specific.** It over-flags on text that is true but not stated in full in the evidence. Its strictness should be calibrated, not assumed.
- **Real model-written notes are almost entirely flagged** (all 60 blocked; no sentence backed). Until a person reviews a sample, this cannot be separated from over-strictness.

## Phase 4: decision rule, threshold and audit log (2026-12-01)
- **The miss-rate promise is conditional on exchangeability** with the calibration claims (filing-sentence edits for five large US companies). It is not a promise about real agent errors in general.
- **It does not bound false alarms.** In domain they were 8%; on VitaminC and WikiBio 60% and 79% of correct claims were flagged. Out of domain the checker stays "safe" by flagging nearly everything.
- **The threshold is not the safety mechanism here.** The judge alone meets the target, so tau is chosen for cost. A different or weaker judge would change this.
- **Audit log:** tampering is detectable, not impossible; a fully rewritten log needs the stored head hash to be caught, and cut-off tail entries need it too.
- **Prose needs the company and fiscal year as input.** Without them prose sentences cannot be checked and the paragraph is flagged, never passed.

## Judge strictness is a trade-off (experiment 0009)
The strict judge flags ~3.6% of genuine claims on dev (faithful paraphrases). The reasoned mode cuts that to
1.6% but passes ~13% of unsupported inferences. No setting removes both errors; production keeps strict.

## Real-output notes are closed-book (experiment 0010)
All three writer families were asked from memory, so nearly every note is wrong and gets blocked. That shows
catch rate on fabrication, not false-alarm rate on correct writing. A writer given the filing is still to do.

## Realistic grounded writing breaks the checker (experiment 0012)
On notes written from filing excerpts, about 40 of 43 numeric contradictions look false (segments, changes,
parts, definitions), and the local gate blocks most prose the judge accepts. Do not quote the synthetic false
contradiction or false alarm rates without this.

## Found on fresh companies (0013)
- Fiscal-year naming is read from each company's filings (0015). Not yet tested on an unseen company that names
  years this way.
- A comparison ("$14.91 from $15.11") gives both figures the same year, so the earlier one is called wrong.
- The extractor sometimes returns no readable answer (21 of 200 paragraphs); the paragraph is flagged.
- Filings without numbered headings in the body get approximate section labels, from section titles.
