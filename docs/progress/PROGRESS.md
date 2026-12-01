# Running progress log

Newest entries at the bottom. Copy the template below for each change.

## Entry template
### [Phase N] YYYY-MM-DD: short title
**What changed:** files and functions touched
**Why:** the problem this solves; what breaks without it
**How it works:** numbered walkthrough in plain words, with short excerpts
**Concepts used:** terms from PLAN.md section 11
**How to check it:** command to run and the expected output
**Teach-back:**
1.
2.
3.
**My answers (fill in yourself):**

---

## Entries
(none yet)

### [Phase 0] 2026-11-30: repository initialised and pushed
**What changed:** added `.gitignore`, `README.md`; created the git repository and pushed the plan and documentation scaffolding to GitHub (`ventikaa/Assay`, private).
**Why:** a remote copy gives version history and a place for CI later. `.gitignore` keeps secrets (`.env`) and large reproducible files (raw downloads, model-call caches, the database) out of version control.
**How it works:**
1. `git init -b main` makes a local repository whose first branch is `main`.
2. `.gitignore` lists patterns Git must never track; `.env` is there because API keys must never be committed.
3. The first commit records the plan and docs; `git push` uploads it to the empty GitHub repository.
**Concepts used:** version control, commit, remote, `.gitignore`.
**How to check it:** `git log --oneline` shows one commit; `git status` shows a clean tree.
**Teach-back:**
1. Why does `.env` belong in `.gitignore` even in a private repo?
2. Why are model-call caches ignored but the results JSON files will not be?
3. What does it mean that a commit is a snapshot, not a diff?
**My answers (fill in yourself):**

### [Phase 0] 2026-11-30: project skeleton, tooling and CI
**What changed:** `pyproject.toml`, `Makefile`, `.env.example`, `.github/workflows/ci.yml`, empty-but-importable package `assay/`, test folders.
**Why:** before any real logic, the project needs one command that installs everything, one that checks everything, and a machine that runs those checks on every push. Without this, "it works on my laptop" is the only evidence you have.
**How it works:**
1. `pyproject.toml` declares the package name (`assay`), the Python version (3.11+), the runtime dependencies (`pydantic` for validated data types, `httpx` for web requests) and the development tools (`pytest` for tests, `hypothesis` for property-based tests, `ruff` for linting and formatting, `mypy` for type checking).
2. `make install` creates a private virtual environment in `.venv/` (an isolated copy of Python and packages, so this project's versions never clash with others) and installs the project in editable mode (`-e`: changes to the code take effect without reinstalling).
3. `make check` runs three gates: `ruff` (style and common bugs), `mypy --strict` (type mistakes before running), `pytest` (behaviour).
4. `.github/workflows/ci.yml` runs the same three gates on GitHub for every push. CI has no API key, so it can never spend money.
**Concepts used:** virtual environment, editable install, linting, static type checking, continuous integration (CI).
**How to check it:** `make check` ends with "All checks passed!", "Success: no issues found", and "21 passed".
**Teach-back:**
1. What problem does a virtual environment solve?
2. Why does CI deliberately have no API key?
3. What kind of bug does `mypy` catch that `pytest` might not?
**My answers (fill in yourself):**

### [Phase 0] 2026-11-30: core types and the three interfaces
**What changed:** `assay/core/types.py`, `assay/core/interfaces.py`, `tests/unit/test_types.py`.
**Why:** every later module (extractor, verifiers, scorer, audit log) passes the same objects to each other. Defining them once, strictly, means a mistake such as a probability of 1.5 or an edited claim fails loudly at the boundary instead of silently corrupting results.
**How it works:**
1. `Claim` is one checkable statement. Money values are `Decimal`, not `float`, because floats cannot represent most decimal fractions exactly (0.1 + 0.2 != 0.3), which would break exact number checking.
2. `rounding_unit` records how precisely the author wrote a number. "$4.2 billion" means the real value could be anywhere within half of 0.1 billion either side, so a true value of 4.19 billion must count as a match. Phase 2 uses this.
3. `Evidence`, `Finding`, `Verdict` carry what was found and decided. Finding labels keep `NOT_FOUND` ("no evidence") separate from `CONTRADICTED` ("evidence says otherwise"), because treating them the same is a classic bug.
4. All models are `frozen` (cannot be modified after creation) and `extra="forbid"` (unknown fields are rejected), so typos and silent edits fail immediately.
5. `interfaces.py` defines `EvidenceSource`, `Verifier`, `Policy` as `Protocol`s: they describe a shape ("has a verify method") and any class matching it qualifies. Later, a new verifier plugs in without changing existing code.
**Concepts used:** Pydantic validation, immutability, `Decimal` vs `float`, Protocols (structural typing), enums.
**How to check it:** `.venv/bin/pytest tests/unit/test_types.py` shows 9 passing tests.
**Teach-back:**
1. Why is `Decimal("0.1") + Decimal("0.2")` safer than `0.1 + 0.2` for this project?
2. What would go wrong if NOT_FOUND and CONTRADICTED were one label?
3. How does a Protocol differ from a base class you must inherit from?
**My answers (fill in yourself):**

### [Phase 0] 2026-11-30: cached, budget-capped model client
**What changed:** `assay/llm/cache.py`, `budget.py`, `client.py`, `backends.py`, `tests/unit/test_llm.py`.
**Why:** model calls cost money, are slow, and give varying answers. One doorway for all calls lets us (a) never pay twice for the same request, (b) stop before overspending, (c) rerun experiments with identical answers, and (d) run tests with no network.
**How it works:**
1. `LLMClient.complete(request)` turns the request (model, prompt, system text, temperature, max tokens) into a fingerprint: write it as canonical JSON (sorted keys, no spaces) and take its SHA-256 hash. Same request, same fingerprint.
2. If the fingerprint is in the disk cache, return the saved answer. Cache hits are free and do not touch the budget.
3. In **offline mode**, a miss raises `CacheMissError` instead of calling out. CI and tests use this so they can never spend money.
4. Otherwise: `Budget.check()` refuses if the call or cost limit is reached; the backend makes the call; usage is recorded; the answer is saved atomically (write a temp file then rename it, so a crash can't leave a half-written entry).
5. `FakeBackend` returns deterministic text for tests. `AnthropicBackend` makes real calls, reading the key from the `ANTHROPIC_API_KEY` environment variable; the key is never stored or cached. It is not tested live yet (no key was used in this phase).
6. The budget is checked before and updated after each call, so a run can overshoot by at most one call. Pricing is supplied by you, because Assay does not hardcode prices that may change.
**Concepts used:** hashing and fingerprints, canonical JSON, caching, atomic file writes, fail-closed behaviour, dependency injection (the backend is passed in, which makes it swappable).
**How to check it:** `.venv/bin/pytest tests/unit/test_llm.py` shows 12 passing tests, including "second identical request is served from cache" and "offline mode refuses a cache miss".
**Teach-back:**
1. Why sort keys before hashing the request?
2. Why do cache hits not count against the budget, and why is that safe?
3. What does "overshoot by at most one call" mean, and how would you tighten it?
**My answers (fill in yourself):**

### [Phase 0] 2026-11-30: OpenRouter backend, provider pinning, per-model pricing
**What changed:** `assay/llm/backends.py` (new `OpenRouterBackend`), `assay/llm/client.py` (`provider`, `json_schema`, `served_by`, per-model prices), `assay/llm/budget.py` (per-call price override), `.env.example`, `tests/unit/test_openrouter.py`.
**Why:** you want to try many model families (Claude, OpenAI, Gemini, Kimi, DeepSeek, Qwen) without writing a new integration for each. OpenRouter is one OpenAI-style API that reaches all of them. Keeping `AnthropicBackend` means there is always a direct, known route to fall back on.
**How it works:**
1. `OpenRouterBackend.build_body` turns an `LLMRequest` into the JSON body OpenRouter expects: model, messages (system then user), temperature, max tokens.
2. If the request carries a `json_schema`, the body asks for strict structured output and sets `require_parameters`, so only providers that actually honour the schema are used.
3. If the request pins a `provider`, the body lists only that provider and disables fallbacks, so the same model name can't silently be served by a different provider with different behaviour.
4. `complete` sends the request with your key in the `Authorization` header (read from the environment, never stored), then reads text, token counts and the provider that answered. It **fails closed**: an HTTP error, an empty answer or missing token usage raises instead of returning something that looks like a result.
5. `provider` and `json_schema` are part of the cache fingerprint, so changing either is a different cache entry. The provider that answered (`served_by`) is saved with each cached answer.
6. `LLMClient` takes a `pricing_by_model` table, so the budget charges each model at its own rate. `Budget.pricing` stays as the safe default (use the most expensive rate).
**Concepts used:** OpenAI-compatible API, structured output / JSON Schema, provider pinning, fail closed, mock HTTP transport in tests (no real network).
**How to check it:** `.venv/bin/pytest tests/unit/test_openrouter.py` shows 10 passing tests. The backend has **not** been called against the real service yet, and its request fields follow OpenRouter's docs as I understand them, so they are marked [verify]. First live call: one tiny request with a limit of 1.
**Teach-back:**
1. Why disable fallbacks when pinning a provider?
2. Why does the cache key include the provider and the schema?
3. What would "fail closed" look like if the usage field were missing, and why is that better than assuming zero tokens?
**My answers (fill in yourself):**

### [Phase 0] 2026-11-30: model bake-off (smoke test)
**What changed:** `assay/llm/probes.py`, `assay/llm/bakeoff.py`, `bakeoff.example.json`, `tests/unit/test_bakeoff.py`.
**Why:** model price lists disagree and say nothing about quality. A tiny repeatable test screens out models that can't return valid JSON, can't turn "$4.2 billion" into 4200000000, or ignore "use only the passage". It decides which models are worth trying on the real dev split. It is NOT a result about Assay: the 20 probes are hand-written with fictional companies.
**How it works:**
1. `probes.py` holds 10 extraction probes (text plus the exact expected values) and 10 judge probes (passage, claim, expected label), plus the system prompts and JSON schemas.
2. `parse_json_strict` parses exactly what the model returned. Code fences or chatty prose count as invalid, because a real pipeline can't parse them. Numbers become `Decimal`, so 0.184 stays exactly 0.184.
3. `score_extraction` gives recall (how many expected values were found) and precision (how many returned values were right). Each returned value can match at most one expected value.
4. `run_candidate` sends all 20 probes through the shared `LLMClient` (so caching and the budget apply) and records valid-JSON rate, accuracy, tokens, estimated cost, latency (cached calls excluded), the provider that answered, and **cost per fully-correct answer**.
5. `python -m assay.llm.bakeoff --config bakeoff.json --max-cost 2.0` runs every candidate and prints a table. `--dry-run` swaps in a fake model to test the plumbing for free. Prices are never guessed: you fill them in from each provider's pricing page.
**Concepts used:** precision and recall, cost per correct answer, smoke test vs benchmark, strict parsing, shared cache and budget.
**How to check it:** `.venv/bin/pytest tests/unit/test_bakeoff.py` shows 12 passing tests, including a perfect model scoring 100% and a model that wraps JSON in code fences scoring 0% valid.
**Teach-back:**
1. Why is a smoke test with 20 fictional probes not allowed to appear in the results table of the README?
2. Why count code-fenced JSON as invalid?
3. Why rank models by cost per correct answer, not cost per token?
**My answers (fill in yourself):**

### [Phase 0] 2026-11-30: `.env` loader and a real bake-off shortlist
**What changed:** `assay/config.py` (new), `tests/unit/test_config.py` (new), `assay/llm/bakeoff.py` (calls the loader), `bakeoff.json` (11 candidates with live prices).
**Why:** the keys live in a git-ignored `.env` file, but Python does not read `.env` by itself, so the backends would have found no key. The shortlist replaces my earlier guesses with real numbers.
**How it works:**
1. `load_dotenv` reads `NAME=value` lines, skips comments and blanks, strips quotes, and sets each variable in the environment **only if it is not already set** (a real shell setting wins). It returns the variable *names* it set and never prints values.
2. `bakeoff.py` calls it once at startup, then `OpenRouterBackend` reads `OPENROUTER_API_KEY` from the environment as before.
3. `bakeoff.json` was built from OpenRouter's public model list (`/api/v1/models`), fetched on 2026-11-30: six cheap-tier models for generation and extraction, five mid-tier models for judging, spread across Anthropic, OpenAI, Google, DeepSeek, Z.ai, Qwen and Moonshot. Models with an `expiration_date`, `:batch` listings, and models without structured-output support were left out.
**Concepts used:** environment variables, secrets handling, reproducibility (prices and date recorded with the config).
**How to check it:** `.venv/bin/pytest tests/unit/test_config.py` shows 3 passing tests; `python -m assay.llm.bakeoff --config bakeoff.json --dry-run` prints an 11-row table without any key.
**Teach-back:**
1. Why should an existing environment variable win over the `.env` file?
2. Why does the loader return names but never values?
3. Why record the date the prices were read?
**My answers (fill in yourself):**

### [Phase 0] 2026-11-30: first live calls, a real bug, and the smoke-test results
**What changed:** `require_parameters` became opt-in (`assay/llm/client.py`, `backends.py`), `EmptyAnswerError` added, the bake-off now continues past a failing candidate, `docs/decisions/0001-model-selection.md` drafted.
**Why:** the first live bake-off failed with 404s on four models. A tiny diagnostic call showed the cause: I had told OpenRouter to route only to endpoints supporting *every* parameter, and for some models that matched no endpoint at all. Without that setting the same calls returned 200.
**How it works:**
1. `require_parameters` is now a field on the request (default off) and part of the cache fingerprint.
2. Not enforcing the schema at the router is safe for measurement, because `parse_json_strict` still rejects any answer that is not exactly valid JSON, so a model that ignores the schema scores as invalid.
3. A model that returns no text (a reasoning model that spends its tokens thinking) now raises `EmptyAnswerError`; the bake-off counts it as a failed answer instead of crashing the candidate.
4. One broken candidate no longer aborts the others, but a `BudgetExceededError` is never swallowed.
**Concepts used:** debugging by isolating one variable, fail closed vs fail soft, reasoning models and token budgets.
**What the run showed:** 6 of 11 models tied at ~100% (the probes are too easy to rank them). Kimi K2.6, Gemini 3.7 Flash and DeepSeek V4 Pro were inconsistent. Qwen returned 502 errors. Sonnet 5.5 returned 402 because the account has no purchased credits (`/credits` shows total_credits 0), even though the key's own limit is $25. The key limit is only a ceiling; it is not money.
**How to check it:** `make check` passes (48 tests); `bakeoff_results.json` holds the raw numbers.
**Teach-back:**
1. Why did removing one request setting fix the 404s, and how did we find that out?
2. Why is it safe to stop enforcing the schema at the router if we parse strictly afterwards?
3. Why can a key limit of $25 coexist with $0 of credits?
**My answers (fill in yourself):**

### [Phase 1] 2026-11-30: cached SEC client and company verification
**What changed:** `assay/evidence/sec.py` (new), `tests/unit/test_sec.py` (new), `bench/companies.json` (generated), `docs/decisions/0002-companies-and-splits.md`, `docs/ROADMAP.md`.
**Why:** the whole benchmark rests on SEC data. Before building anything on top, we needed (a) a polite client that follows the SEC's rules and never downloads the same page twice, and (b) proof that the 16 companies are what we assumed.
**How it works:**
1. `SecClient.get_json(url)` first looks in an on-disk cache (the fingerprint of the URL is the filename). On a miss it waits so requests stay at least 0.2 s apart (the SEC asks for under 10 per second), sends a `User-Agent` header with your contact string, raises on any HTTP error, and saves the answer. The contact string comes from `.env` and is never written to the cache.
2. `resolve_ticker` finds a ticker in the SEC's own `company_tickers.json` and returns the 10-digit company identifier (CIK, zero-padded).
3. `profile_company` downloads that company's "submissions" record and extracts the official name, fiscal year end (as MMDD) and the most recent annual filings.
4. `--override TICKER=CIK` handles a ticker that points at a new legal entity. Exxon is the live example: in 2026 it reorganised under a holding company, so the ticker XOM now points at a new CIK with no 10-K, while all the history sits under the old CIK. Using the ticker blindly would have produced a company with no data.
**Concepts used:** rate limiting, on-disk caching, mock HTTP transport in tests, entity resolution (mapping a name or ticker to the right legal entity), 52/53-week fiscal years.
**What the real run showed:** all 16 are 10-K filers with the fiscal year ends we expected; JNJ ends around Jan 3 (52/53-week); XOM needed the override. 17 SEC requests in total.
**How to check it:** `make check` passes (57 tests); `bench/companies.json` lists all 16 with CIK, fiscal year end and recent 10-Ks.
**Teach-back:**
1. Why cache raw SEC responses on disk instead of just calling the SEC each time?
2. What goes wrong if XOM is resolved by ticker alone, and how would you notice?
3. Why do annual-form counts from the "recent" window understate history for companies that file often?
**My answers (fill in yourself):**

### [Phase 1] 2026-11-30: XBRL fact store (393,253 facts for 16 companies)
**What changed:** `assay/evidence/xbrl.py` (new), `tests/unit/test_xbrl.py` (new), `bench/splits.json` (new), `.gitignore` (now ignores all of `data/`).
**Why:** every numeric check in Assay will be a lookup: "what was this company's revenue for this period?" A local database makes that instant and exact, and means the SEC is contacted once, not on every run.
**How it works:**
1. The SEC publishes one "company facts" JSON file per company, holding every tagged number the company ever filed. `build` downloads them through the cached `SecClient` (16 requests, 60 MB cached) and `FactStore.ingest_companyfacts` loads them into SQLite (`data/facts.sqlite`, 96 MB, git-ignored).
2. Each row is a **fact**: concept (e.g. `Revenues`), unit (`USD`), start and end dates, value, and the filing it came from (accession number, form, filing date). Values are stored as text and read back as `Decimal`, so nothing is rounded.
3. A fact with a start date is a **duration** (revenue over a year); one without is an **instant** (total assets on one day). `is_annual_length` accepts 350 to 380 days, so 52-week (364) and 53-week (371) years count as annual.
4. Re-loading a company replaces its rows inside one transaction (all or nothing), so it never doubles up.
5. Only `us-gaap` and `dei` facts are loaded; other taxonomies (like IFRS) are ignored on purpose.
6. The coverage report at the end of `build` prints which revenue tags each **dev and calibration** company used. Test companies are not shown, which follows the rule in decision 0002 (the alias table must not be shaped by test companies).
**What the real data showed (this is why a resolver is needed):**
- **Companies change tags over time.** Apple's annual revenue sits under `SalesRevenueNet` for 2007 to 2017 and under `RevenueFromContractWithCustomerExcludingAssessedTax` from 2017 on (the accounting standard changed in 2017). A lookup for one concept alone would miss half of its history.
- **Different companies use different tags**: Netflix uses `Revenues`; Nike and Take-Two have no `Revenues` at all.
- **The same fact appears in several filings.** Apple's fiscal 2024 revenue ($391.035 billion) is stored three times: in the 2024, 2025 and 2026 10-Ks.
- **The `fy` field is the filing's year, not the period's year.** That same fiscal-2024 fact carries `fy` 2024, 2025 and 2026. Matching a period by `fy` would be wrong; we must match by start and end dates.
- **`frame` is only set on one copy** of each fact, and it is calendar-aligned (`CY2024` for a September-ended year), so it is not a safe key either.
- **Sanity check:** Apple's fiscal 2025 revenue reads $416,161,000,000 from the database, matching the filing.
**Concepts used:** SQLite, transactions, duration vs instant facts, 52/53-week years, schema versus data (the surprises were all in the data), data leakage rule on the alias table.
**How to check it:** `make check` passes (65 tests). `python -m assay.evidence.xbrl` rebuilds the database in a few seconds from the cache.
**Teach-back:**
1. Why can't you match a fact to "fiscal 2024" using the `fy` field?
2. Why store values as text and read them as `Decimal`?
3. Why does the coverage report skip the test companies?
**My answers (fill in yourself):**
