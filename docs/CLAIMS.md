# Claims ledger

Every sentence about this project that appears in the README, a resume, a job description, a deck or a post must have a row here first. If a claim has no evidence file, it does not get used.

| # | Claim (exact wording) | Evidence file + commit | Conditions (data, split, models) | Verified by me on (date) |
|---|---|---|---|---|

Rules:
- Numbers always come with their conditions and a confidence interval.
- "Catches X%" is never stated without saying which error types and which test set.
- Words like "production", "enterprise", "state of the art" are not used.
- Anything not measured is described as a design goal, not a result.

- Verdicts are stable under number formatting, sentence order, injected instructions and repetition (tests/unit/test_metamorphic.py, offline fakes; the LLM extractor is faked, so this covers the verifier and policy, not the extractor).

- Frozen test run (5 held-out companies, experiment 0011): numeric checker caught 98.7% of 154 wrong figures with 0 false contradictions; prose cascade at the calibrated threshold passed 0 of 697 wrong claims and did not pass 7.5% of genuine ones. Synthetic benchmark; see 0007 for outside-data results.

- NOT claimable: low false-alarm or false-contradiction rates on real writing. Experiment 0012 contradicts it.

- Fresh companies (0013, generated claims): text checks caught 99.7% of wrong claims and flagged 3.9% of correct ones; numeric checks contradicted 85.2% of wrong figures (below the 90% target) and passed no paragraph containing an error.
- Versus a plain prompt with the same passages (0014): 92.0% / 10.6% on the same text claims.
