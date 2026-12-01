# Roadmap (after the Dec 16 presentation)

Things deliberately left out of the first release, and what each would need.

| Item | Why it matters | What it needs |
|---|---|---|
| Banks and insurers | Large share of finance | Different XBRL concepts and statement structure; new alias tables |
| Foreign filers (20-F, IFRS) | Spotify, Nintendo-class companies | `ifrs-full` taxonomy, currency handling |
| Other filings (10-Q, 8-K, earnings calls) | Where much agent output draws from | New parsers and period logic |
| Real agent traces at scale | Synthetic errors may be easier than real ones | Collect and label real outputs from several agent systems |
| Other domains (legal, medical) | Generality | New evidence sources and policy packs |
| MCP server and pytest plugin | Easy adoption by other systems | Thin adapters over the three interfaces |
| Rego policy backend | Closed-world, default-deny decisions | Second implementation of the `Policy` interface |
| Small distilled verifier | Cheaper and faster checking | Training data from teacher verdicts; license review |
| Cash including restricted cash as its own metric | Rescues companies like P&G whose cash tag changed in 2019 | New metric and tags; not added to avoid fitting to individual companies after the freeze |
| Company-specific revenue definitions | Walmart and Exxon report two revenue totals | A documented per-company rule about which total counts as revenue |
