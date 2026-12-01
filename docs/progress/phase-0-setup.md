# Phase 0: setup

- **Dates / hours:** 2026-11-30, code scaffolding only. Still open: the items in section 8.
- **Goal:** a project that installs with one command, checks itself with one command, and has the shared types and the model client in place before any real logic.
- **Definition of done (from PLAN.md):** repo skeleton and CI; interfaces and types; LLM client with cache and budget cap; companies picked; SEC access tested; licenses checked; spending cap set.
  **Met:** skeleton, CI, types, interfaces, model client, all with tests.
  **Not yet met:** company list, SEC access test, license checks, spending cap. These need you (see section 8).

## 1. The big picture

```
agent output ──► [Phase 2-3: extract / verify] ──► [Phase 4: score / decide] ──► verdict
                         │                                   │
                         └── both use the shared types ──────┘
                         └── model calls go through one client (cache + budget)
```

Phase 0 builds the two things everything else leans on: the **shared vocabulary** (types and interfaces) and the **single doorway for model calls**.

## 2. Walkthrough of the code

| File | What it is for |
|---|---|
| `assay/core/types.py` | The nouns: `Claim`, `Evidence`, `Finding`, `Verdict`, and the enums (`ClaimType`, `FindingLabel`, `Decision`, `ErrorType`). Frozen, strict, validated. |
| `assay/core/interfaces.py` | `EvidenceSource`, `Verifier`, `Policy` as Protocols: the three plug points. |
| `assay/llm/cache.py` | `cache_key` (fingerprint of a request) and `DiskCache` (atomic read/write of saved answers). |
| `assay/llm/budget.py` | `Budget` and `Pricing`: call and cost limits, checked before each call. |
| `assay/llm/client.py` | `LLMClient.complete`: fingerprint, cache lookup, offline guard, budget check, backend call, save. |
| `assay/llm/backends.py` | `FakeBackend` (tests), `AnthropicBackend` and `OpenRouterBackend` (real calls, keys from environment; OpenRouter can pin a provider and require a JSON schema). |
| `assay/llm/probes.py`, `assay/llm/bakeoff.py` | 20 fictional smoke-test probes and a runner that compares candidate models on validity, accuracy, cost per correct answer. Not a benchmark. |
| `tests/unit/` | 43 tests: types (9), model client (12), OpenRouter backend (10), bake-off (12). |
| `pyproject.toml`, `Makefile`, `.github/workflows/ci.yml` | One-command install and check, and the same check on every push. |

## 3. Design decisions
- **Money is `Decimal`, never `float`**, so exact comparison and rounding are possible later.
- **`rounding_unit` on every numeric claim**, so a correctly rounded number is not flagged as wrong.
- **`NOT_FOUND` separate from `CONTRADICTED`.**
- **Offline mode** in the model client, so CI can never spend money.
- **Pricing supplied by the user**, not hardcoded, because prices change.
- **Package named `assay`** (the plan's earlier `validator/` was renamed).
(Formal decision records for these can go in `docs/decisions/` if you want them there.)

## 4. What went wrong and how it was fixed
- `ruff` flagged two lines longer than 100 characters in the tests. Fixed by wrapping them; `ruff format` then normalised the rest.
- `ruff format` also re-spaced the code block inside `PLAN.md`; harmless, but a reminder that formatters touch files you did not expect.

## 5. Results
No model results yet. `make check` passes: lint clean, `mypy --strict` clean, 43 tests passing.
`AnthropicBackend` and `OpenRouterBackend` have not made a live call yet. The OpenRouter tests use a mock HTTP transport, and its request fields are marked [verify] against the current docs.
The bake-off dry run works end to end with a fake model. Its example config uses placeholder model ids and zero prices on purpose.

## 6. Concepts to be able to explain
Virtual environment; editable install; linting vs type checking vs testing; continuous integration; immutability; `Decimal` vs `float`; Protocol (structural typing); hashing and canonical JSON; caching; atomic write; fail closed; dependency injection.

## 7. Teach-back questions and my answers
See the entries for this phase in `PROGRESS.md`. Answer them in your own words there.

## 8. Known gaps carried into the next phase (your to-do before Thursday)
1. **Companies:** pick 10 to 15 across sectors for the benchmark.
2. **SEC access test:** choose your personal contact string (set `SEC_USER_AGENT` in `.env`), and fetch one company's facts file by hand to see its shape.
3. **License checks:** HHEM, the embedding model, the reranker (see the [verify] marks in PLAN.md).
4. **Spending cap:** set a hard limit in your model provider's dashboard, and put your key in `.env` (never in the repo).
5. **First live call:** one tiny request through each real backend with a call limit of 1.
6. **Bake-off:** copy `bakeoff.example.json` to `bakeoff.json`, fill in real model ids and prices from the providers' live pages, run `python -m assay.llm.bakeoff --config bakeoff.json --max-cost 2.0`, and record the choice in `docs/decisions/`. Time-box it to about 2 hours; drop any model that gives trouble in the first 20 minutes.
7. **Your four hand-written pieces** begin in Phase 2: rounding-interval function, conformal threshold, hash-chain verify, one metamorphic test.
