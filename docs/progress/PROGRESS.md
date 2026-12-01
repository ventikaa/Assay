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
