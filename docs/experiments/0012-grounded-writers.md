# 0012: writers handed the filing (dev), the first realistic false-alarm check

Gemini 3.1 Flash Lite and Mistral Small each wrote 20 notes on the dev companies using only management
discussion passages they were given. Checker: production settings (cascade tau 0.14, Haiku strict, decomposed;
extractor DeepSeek V4 Flash).

**Result: the validator does not work well on this input.**

- 26 of 40 notes blocked, 14 flagged, none passed.
- Numbers: 258 figures; 203 not found (almost all outside the 11 metrics), 12 supported, 43 contradicted.
- Reading all 43 contradictions (the assistant's reading, not a human-verified key): about 40 look like false
  alarms. Causes:
  - segment figures compared with company totals (P&G Beauty sales vs total revenue);
  - changes read as levels ("operating cash flow rose $87 million");
  - parts read as totals ("reduced earnings by $490 million");
  - definition mismatch (Apple "cash and marketable securities"; Walmart "consolidated net income", which
    includes noncontrolling interests);
  - wrong metric (a per-share dividend read as diluted EPS).
  About 3 look like possible real writer errors.
- Prose: 226 sentences. The validator passed about 45. The same strict judge, shown the passages the writer was
  given, supported about 130. About 87 of those were not passed; about 70 of the 87 were stopped by the local
  model gate although the judge accepted them on the validator's own retrieved passages. Counts moved by a few
  between reruns. The judge is a proxy, not ground truth.

**What this overturns.** "0 false contradictions" (0011) holds only on generated claims, which state one total per
sentence. The 7.5% prose false-alarm rate does not transfer either.

**Candidate fixes (not applied).**
1. Prose: drop the local gate (tau = 0). On calibration the judge alone already met the miss-rate target
   (safety floor tau = 0); the cost is more judge calls.
2. Numbers: return not_found, not contradicted, when a figure is a change, a segment or part, or uses a
   definition the fact book does not hold.
3. The five test companies are now used. A fresh untouched set is needed to measure any fix.
