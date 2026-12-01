# Licenses and terms

Metadata below was read from the Hugging Face API on 2026-11-30. **It is a starting point, not a legal check.** For each row, open the model page, read the license line and the "intended use" or "limitations" section of the card, and fill in the last two columns yourself.

| Component | Used for | License (HF metadata) | Notes from metadata | Card read? | Commercial use OK? |
|---|---|---|---|---|---|
| vectara/hallucination_evaluation_model (HHEM-2.1-Open) | grounding verifier | apache-2.0 | needs custom code (`trust_remote_code`): pin a specific revision | | |
| BAAI/bge-small-en-v1.5 | embeddings | mit | | | |
| BAAI/bge-reranker-base | reranking | mit | | | |
| lytang/MiniCheck-Flan-T5-Large | optional grounding baseline | mit | | | |
| bespokelabs/Bespoke-MiniCheck-7B | optional offline baseline only | **none listed in metadata** | earlier source called it non-commercial; read the card | | |

## Data
| Source | Terms to confirm |
|---|---|
| SEC EDGAR filings and XBRL data | SEC's own site terms and fair-access rules (identify yourself, stay under 10 requests per second). Confirm on sec.gov. |

## API-served models (OpenRouter)
Use is governed by OpenRouter's terms and each provider's terms. Generated benchmark outputs are your own data, but read the terms before publishing them. Models used are recorded in `docs/decisions/0001-model-selection.md`.

## Rules
- Prefer MIT or Apache-2.0 components for anything that might later be adapted elsewhere.
- A non-commercial model may be used for private research comparisons, but is never a default dependency.
- When a model needs `trust_remote_code`, pin the exact commit hash you reviewed.


## Reviewed 2026-12-01 (local grounding models actually used)
| Component | License (HF metadata) | Notes |
|---|---|---|
| vectara/hallucination_evaluation_model (HHEM-2.1-Open) | apache-2.0 | Runs custom code from its repository. The two files (73 and 21 lines) were read in full: imports only `transformers` and `torch`; no network, file, or shell access. Pinned to revision `de9a5e6ba9ba49531a022dba17e35ffeb2a6fad8`. Re-read before changing the revision. |
| cross-encoder/nli-deberta-v3-base | apache-2.0 | Standard weights, no custom code. Pinned to revision `6c749ce3425cd33b46d187e45b92bbf96ee12ec7`. |
| google/gemini-3.1-flash-lite (via OpenRouter) | provider terms | Used only to write fabricated and inference test claims. |
The "Card read?" and "Commercial use OK?" columns above still need a person to read each model card.

## Outside datasets used for evaluation (added 2026-12-01)
| Dataset | License (HF metadata) | Use here |
|---|---|---|
| tals/vitaminc (VitaminC) | CC-BY-SA 3.0 | A sample of 600 test claims, downloaded at run time to `data/external/` (git-ignored). Not redistributed in this repository. |
| potsawee/wiki_bio_gpt3_hallucination (SelfCheckGPT WikiBio) | CC-BY-SA 3.0 | All 238 passages (about 1,900 sentences), downloaded at run time to `data/external/` (git-ignored). Not redistributed. |
| lytang/LLM-AggreFact | CC-BY-ND 4.0, **gated** | Not used. It needs an account holder to accept the dataset's terms and use an access token. Optional follow-up if you choose to do that yourself. |
Result files in `results/external/` contain per-row labels and our predictions (sentence text is included for WikiBio and VitaminC claims); they are derived from CC-BY-SA data, so keep attribution if you share them.
