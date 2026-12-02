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
