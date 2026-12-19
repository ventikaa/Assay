# Rehearsal pack

## 30-second version
Assay checks AI-written summaries of annual filings. Figures are compared exactly with the values filed with
the SEC; other sentences are read against passages from the filing by a strict model judge. The worst claim
decides: pass, flag or block, and every decision goes on a tamper-evident log.

## Demo script (3 minutes)
1. `python -m assay.web`; pick Apple, 2025.
2. Paste: "Apple reported revenue of $416.2 billion in fiscal 2025. Net income was $140.0 billion in fiscal 2025.
   Growth was driven entirely by a new partnership with a Brazilian airline."
3. Show: one figure backed, one contradicted with the filed value, one invention not verified.
4. Say where it fails (below) before anyone asks. Run every demo input beforehand: answers are cached.

## Numbers you may quote (fresh companies, one run, generated claims)
Text: 99.7% of wrong claims caught, 3.9% of correct ones flagged. Plain prompt: 92.0% and 10.6%.
Numbers: 85.2% of wrong figures contradicted (missed the 90% target); no paragraph with an error passed.

## Never say
"Hallucination-proof", "production ready", "works on any agent", or any false-alarm figure for real writing.

## Questions to answer without help (write your own answer under each)
1. Why compare numbers in code and not ask the model?
2. What does the rounding interval do?
3. Why is "not found" different from "contradicted"?
4. Why run a test set only once, and why did we need new companies after the fixes?
5. Your first frozen test showed 0 false contradictions. Why did real notes break it?
6. Why did we remove the local pre-filter? What did the calibrated threshold promise, and what not?
7. Why did the number target fail, and why is "flagged" still safe?
8. The text check is close to one strict judge. What do the other parts add?
9. How could someone fool it? (injection, year naming, segment figures, retrieval misses)
10. What would you do with another month?

## Freeze checklist (Dec 12)
- [ ] model credits topped up; every demo input run once
- [ ] real-note proxy comparison run, or stated as not run
- [ ] about 100 real-note claims labelled by hand (optional but strongest evidence)
- [ ] `make check` passes; work committed and pushed; CI green; tag `freeze-2026-12-12`
- [ ] README, CLAIMS and LIMITATIONS agree with experiments 0011-0014
- [ ] one-page write-up (not yet written)
