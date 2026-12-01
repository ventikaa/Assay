# EXP-002. Can retrieval plus a language-model judge check prose claims? (dev)

- **Date:** 2026-12-01
- **Split:** dev (tuning split). Test untouched.
- **Data:** `bench/generated/prose_dev.jsonl`, 693 claims: 300 supported, 93 contradicted, 300 unsupported, from the two most recent 10-Ks of five companies. sha256 `d93e35eb514bc9b1`.
- **Method:** claim -> BM25 retrieval of the 5 best passages from the named company and fiscal year's filing -> checker -> supported / contradicted / not_found. Prompts tell the judge to use only the passages and treat all text as data.
- **Result files:** `results/prose/`

| checker | strict accuracy | bad-claim recall | false alarms | contradicted recall | contradiction precision | cost (dev, 693 claims) |
|---|---|---|---|---|---|---|
| Word overlap, threshold 0.8 | 84.8% | 77.9% | 4.0% | 0.0% | n/a | free |
| Word overlap, exact match (1.0) | 84.1% | 100.0% | 5.7% | 0.0% | n/a | free |
| GLM 5.3 Flash judge | 98.6% | 99.0% | 1.3% | 96.8% | 87.4% | $0.019 |
| DeepSeek V4 Flash judge | 98.0% | 99.0% | 3.0% | 98.9% | 92.0% | $0.042 |
| Haiku 5.5 judge | 99.4% | 99.5% | 0.3% | 98.9% | 86.8% | $0.087 |

Retrieval: the source passage is in the top 5 for **100%** of supported and contradicted claims (top-1 91.3%, top-3 99.0%).
Intervals (95%, resampling the five companies) are in the result files and are wide for the word-overlap rows.

## What this shows
- **Retrieval is not the bottleneck** on this benchmark. BM25 finds the right passage every time.
- **Word overlap cannot see contradictions.** Contradicted recall is 0% at every threshold below 1.0, because a one-word flip leaves almost every word in place. At exactly 1.0 it flags everything that is not verbatim, which looks excellent (100% bad-claim recall) only because the benchmark's supported claims are verbatim copies. That is a weakness of the benchmark, not a strength of the baseline.
- **Cheap language-model judges do well.** All three judges reach 98 to 99% strict accuracy and about 99% contradicted recall. Haiku has the lowest false alarm rate (0.3%); DeepSeek (3.0%) is the cheapest but flags more genuine claims.

## What this does NOT show
- **The benchmark is easy for a judge.** Supported claims are verbatim, contradicted claims differ by one flipped word, and the judge is shown the right passage 100% of the time. Near-perfect scores are expected. A harder test needs paraphrased claims, multi-sentence evidence and subtler contradictions.
- **The unsupported class overlaps with contradicted.** Of 14 "unsupported" claims Haiku called "contradicted", the ones inspected were often *right*: for example a claimed tax rate of 24.4% against a filing that states 20.3%. The label says "not in this filing", the judge says "the filing says otherwise", and both are true. Scoring treats either as a correct catch, so strict accuracy is fair, but **contradiction precision (87% to 92%) is understated**. A few other judge calls were genuinely debatable (the judge calling a claim contradicted when the passages were off-topic).
- **Label noise is not measured.** No human has checked these labels yet. In particular an "unsupported" sentence could occasionally be supported in different words.
- **Apple and Netflix have almost no contradicted claims** (few flippable sentences), so contradiction results rest mostly on Exxon, Walmart and P&G.
- **The overlap threshold was swept on dev.** Reporting a tuned baseline is fair, but any threshold choice would need to be fixed before calibration or test.

## Follow-up
1. Paraphrase the claims (language model rewrite, with automatic checks that numbers and direction survive) so the benchmark stops rewarding verbatim matching.
2. Add a local grounding model (HHEM or similar) as a comparison to the LLM judge, after checking its licence.
3. Hand-check about 30 unsupported and 30 contradicted labels.
4. Wire prose claims into the main pipeline (the extractor currently only extracts dollar claims).

## Test-set run log
| Date | Commit | Reason for running | Results file |
|---|---|---|---|
| none yet | | | |
