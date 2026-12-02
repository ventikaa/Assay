# Assay

Claim-level verification for AI agent output. Give it a paragraph an AI agent wrote about a
company; it checks each claim against the company's SEC filings and returns one decision:

| Decision | Meaning |
|---|---|
| **PASS** | every claim was checked and backed |
| **FLAG** | something could not be backed, so a person should look |
| **BLOCK** | something is contradicted by the filings, or by the paragraph itself |

The worst claim decides. Every decision is written to a tamper-evident log.

## How it works

```
paragraph --+--> dollar figures --> extract (a model copies, code does the arithmetic)
            |                       compare with the value filed with the SEC (exact, rounding-aware)
            |                       check the paragraph does not contradict itself
            |
            +--> every other sentence --> retrieve passages from the company's filing
                                          local NLI model scores support (free)
                                          score below the threshold --> not backed (FLAG)
                                          otherwise a judge confirms, part by part
            --> decision (PASS / FLAG / BLOCK) --> hash-chained audit log
```

Ideas that matter:
- **Numbers are checked by code, not by a model.** A model only copies the amount as written.
- **"Could not check" is never "contradicted".** Missing evidence flags; it does not block.
- **The threshold is calibrated, not guessed**: conformal risk control on held-out companies
  caps how often a wrong claim is passed, and the evaluation says where that promise breaks.
- **Fail closed everywhere**: a malformed answer, an unreadable claim or a missing filing
  becomes a FLAG, never a PASS.

## Status: research prototype

It is a measured prototype on 16 large US companies, not a product. Read `docs/LIMITATIONS.md`
before quoting any number: scores on my synthetic benchmarks (95 to 99%) fell to 77 to 86% on
outside data, and the settings are domain-specific.

## Where to read next
- `PLAN.md`: the original technical plan and a glossary of the ideas used
- `docs/experiments/`: every result, with what it does and does not show
- `docs/decisions/`: why the companies, splits and models were chosen
- `docs/progress/`: a walkthrough of what was built and why, with questions to test understanding
- `docs/LIMITATIONS.md`, `docs/DATA_NOTES.md`, `docs/LICENSES.md`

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

Personal research project. Public data only.
