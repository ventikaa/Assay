# 0015: three known problems, and a blind sheet for hand labels

Date: 2026-12-05. Everything below was checked on the five "fresh" companies, which are now **development data**:
the fixes came from looking at them. No number here is a measurement on unseen companies.

## Hand labels (not yet done)
`python -m assay.eval.labels sample` drew 100 sentences at random (seed 11) from the 40 fresh grounded notes.
The file holds no verdicts. `serve` is the labelling page (judged against the passages the writer was given); `score` compares the labels with the verdicts saved
before these fixes (`results/fresh/grounded.json`), so it measures the 0013 version.
Limits: one labeller, who owns the project; the labeller had already been told that the Home Depot
"wrong figure" calls looked false.

## Fixes
| Problem | Cause found | Change |
|---|---|---|
| Extractor returned nothing readable | The reply hit the 1,500-token limit (cut off or empty) | Retry gets 6,000 |
| Home Depot years off by one | We named a year by its end date; Home Depot names it one earlier | `naming_offset` reads the name from the company's own filings |
| No Item 7 for McDonald's, Intel | Body has section titles only; Item numbers are in an index at the end | Fall back to section titles |

## Checks (development data)
- Extraction: 19 of the 21 failed paragraphs now give claims on a live retry.
- Number benchmark without Home Depot (160 paragraphs, 128 wrong figures): wrong figures contradicted 89.1% ->
  97.7%; false contradictions 0.2% both; clean paragraphs flagged 5.8% -> 4.3%; no wrong paragraph passed.
- Home Depot's generated claims were written with the old year names, so they cannot be compared. Its 8 notes
  were rerun with the years renamed: figures supported 4 -> 15, contradicted 7 -> 5. By my reading, 3 of the 5
  are false (see below) and 2 come from a note that calls last year's figures "fiscal 2025", repeating the wrong
  year we put in the writer's prompt.
- Text of the filing chunks is unchanged for all five companies; only year and section labels moved.
  The section fallback affects which passages writers are handed, not how anything is checked.
- Only Home Depot among the 20 companies gets a non-zero offset.

## Found, not fixed
"Diluted EPS shifted to $14.91 from $15.11" gives both figures the same year, so the earlier one is called wrong.

## Next
New unseen companies, targets written first, one run. Corpus before this change: `data/corpus_before_0015/`.
