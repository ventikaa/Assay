# Assay

**Claim-level verification for AI-written company summaries.** Give it a paragraph about a company. It checks each claim against that company's SEC filings and returns one decision.

| Decision | Meaning |
|---|---|
| `PASS` | every claim was checked and backed |
| `FLAG` | something could not be backed, so a person should look |
| `BLOCK` | the filings, or the paragraph itself, contradict something |

The worst claim decides. Nothing is averaged.

## How it works
```
paragraph ─┬─ dollar figures ─► model copies the amount, code does the arithmetic ─► compare with filed value
           └─ other sentences ─► retrieve filing passages ─► local NLI model ─► LLM judge ─► finding
                                                   findings ─► policy ─► hash-chained audit log
```
- **Code checks numbers, not a model.**
- **"Could not check" is never "contradicted".** Missing evidence flags; it does not block.
- **The threshold is calibrated** with conformal risk control on held-out companies.
- **It fails closed.** An unreadable claim or missing filing becomes `FLAG`.

## Results
| Run | Wrong claims caught | Correct claims flagged |
|---|---|---|
| Frozen test, 5 unseen companies: numbers | 98.7% of 154 | 0% of clean outputs |
| Frozen test: text | 100% of 697 (none passed) | 7.5% |
| Fresh companies: text | 99.7% of 715 | 3.9% of 284 |
| Fresh companies: numbers | 85.2% of 162 (**target was 90%**) | 7.2% of clean paragraphs |
| Plain "is this supported?" prompt, same text claims | 92.0% | 10.6% |

**These are generated benchmarks, and real writing is much harder.** On 40 model-written notes, the version tested blocked 26, flagged 14 and passed none, mostly from false alarms on segment figures and year-over-year changes. Scores on outside datasets fell to 77–86%. Treat this as a research prototype.

## Run it

```bash
make install        # create .venv and install (add the local extra for the local models)
make check          # lint, type check, tests (no network, no model calls)
```

Needs an OpenRouter key and an SEC contact string in `.env` (copy `.env.example`). Data is
public (SEC EDGAR); nothing proprietary is used.

```bash
python -m assay.evidence.sec --tickers AAPL XOM ...          # verify companies on EDGAR
python -m assay.evidence.xbrl                                # build the local fact database
python -m assay.corpus.build                                 # cut filings into passages
python -m assay.bench.generate --split dev --variant hard    # numeric benchmark
python -m assay.bench.generate_prose_hard --split dev        # prose benchmark
python -m assay.eval.report_hard results/prose_hard          # per-class results table
python -m assay.core.audit path/to/audit.jsonl               # verify an audit log
```

## Read more
`docs/experiments/` (every result), `docs/decisions/`, `docs/LIMITATIONS.md`.

Personal research project. Public data only.
