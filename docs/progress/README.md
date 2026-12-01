# Progress logs: a walkthrough of the code

Purpose: explain what was built, in plain words, so you can read it and learn it.
Two layers:
1. **Running log** (`PROGRESS.md`): one entry every time code changes, newest at the bottom.
2. **Phase logs** (`phase-N-*.md`): written when a phase is done. A self-contained walkthrough of that phase, built from the running entries, with the final design, the key code paths, and what to be able to explain.

Each running entry answers six questions:
1. **What changed** (files, functions)
2. **Why** (what problem it solves, what would break without it)
3. **How it works** (step-by-step walkthrough, with small code excerpts)
4. **Concepts used** (link to the glossary section in PLAN.md section 11)
5. **How to check it** (the exact command and what you should see)
6. **Teach-back** (3 questions to answer before moving on)

Rule: no code change is "done" until its entry exists.
