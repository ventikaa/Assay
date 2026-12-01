# Assay

Claim-level verification for AI agent output (an agent output validator).

Assay takes an agent's text output and the evidence it should be based on, splits it into individual factual claims, checks each claim with the cheapest reliable method, and returns PASS / FLAG / BLOCK with a tamper-evident audit log.

**Core idea:** numbers should be checked by code against structured filed data, not by a model. Prose is checked with retrieval and a grounding model. Accuracy is measured on a benchmark with known ground truth, so every claim in this repo comes with a reproducible table.

## Status
Early development. Nothing is measured yet, so there are no results to report.

- Technical plan: [PLAN.md](PLAN.md)
- Progress walkthroughs: [docs/progress/](docs/progress)
- Decisions, experiments, data notes, limitations: [docs/](docs)

Personal research project. Uses public data only.
