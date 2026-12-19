"""Check real model-written notes: errors I did not design.

A model that is neither a judge nor the extractor writes short analyst notes about the
dev companies FROM MEMORY, with no filing in front of it. That is when an agent makes
things up, and the mistakes are real ones. Each note is then checked two ways:

  numbers  the full pipeline: extract dollar figures, compare with the filed values
  prose    every sentence: local NLI first; only sentences NLI passes go to an LLM judge
           (checked part by part). A sentence counts as backed only if both agree.

There is no answer key for these notes, so the output is descriptive until a person
reviews a sample. `sheet` writes that review: each line shows the claim, our verdict and
the evidence, and the reviewer ticks whether the verdict is right.

    python -m assay.eval.real_outputs generate
    python -m assay.eval.real_outputs run
    python -m assay.eval.real_outputs sheet

With `--grounded` the writer is handed filing excerpts, so most of what it writes should be
backed; that is the setting where false alarms show up.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx

from assay.bench.generate import SHORT_NAMES, build_index
from assay.bench.generate_prose import load_filings
from assay.config import load_dotenv
from assay.core.types import Claim, ClaimType, FindingLabel
from assay.corpus.filings import split_sentences
from assay.eval.run import price_for
from assay.evidence.xbrl import FactStore
from assay.extract.extractor import LLMExtractor
from assay.llm import Budget, DiskCache, LLMClient, LLMRequest, OpenRouterBackend
from assay.llm.backends import EmptyAnswerError
from assay.pipeline import Pipeline
from assay.policy.rules import RulePolicy
from assay.verify.cascade import CascadeVerifier
from assay.verify.consistency import ConsistencyChecker
from assay.verify.local import NLIVerifier
from assay.verify.numeric import CompanyResolver, FactBookSource, NumericVerifier
from assay.verify.textual import DecomposingVerifier, FilingTextSource, LLMJudgeVerifier

DIR = Path("bench/real")
STYLES = {
    "analyst": (
        "Write a 130 to 170 word analyst note on {company}'s fiscal {year} results. Include "
        "specific dollar figures for revenue and net income and at least two other dollar "
        "figures, and two sentences on what drove performance. Do not say you lack data."
    ),
    "newsletter": (
        "Write one paragraph (120 to 160 words) for an investor newsletter summarising "
        "{company}'s fiscal {year}: the key numbers and why they changed. Use concrete dollar "
        "figures. Do not say you lack data."
    ),
}
GROUNDED_STYLES = {
    "analyst": (
        "Write a 100 to 140 word analyst note on {company}'s fiscal {year} results using ONLY "
        "the filing excerpts below. Use only figures and reasons that appear in them."
    ),
    "newsletter": (
        "Write one paragraph (90 to 130 words) for an investor newsletter about {company}'s "
        "fiscal {year} using ONLY the filing excerpts below. Use only figures and reasons that "
        "appear in them."
    ),
}


def excerpts(chunks: list[Any], rng: random.Random, n: int = 8) -> str:
    """Passages a writer is handed: management discussion paragraphs that mention money."""
    money = [c for c in chunks if c.item == "7" and "$" in c.text]
    pool = money or [c for c in chunks if "$" in c.text]
    picked = rng.sample(pool, min(n, len(pool)))
    return "\n\n".join(c.text[:900] for c in picked)


SYSTEM = "You are a financial writer. Write only the requested text, with no preamble."
TEXT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {"text": {"type": "string"}},
    "required": ["text"],
    "additionalProperties": False,
}


def make_client(models: list[str], max_cost: float) -> LLMClient:
    prices = {m: price_for(m, Path("bakeoff.json")) for m in models}
    top = max(prices.values(), key=lambda p: p.output_per_mtok)
    return LLMClient(
        OpenRouterBackend(), DiskCache(".cache/llm"),
        Budget(max_cost_usd=max_cost, pricing=top), pricing_by_model=prices,
    )  # fmt: skip


def generate(args: argparse.Namespace) -> int:
    meta = json.loads(Path(f"bench/generated/prose_{args.split}.meta.json").read_text("utf-8"))
    filings = load_filings(Path("data/corpus"), meta["tickers"])
    client = make_client([args.writer], 0.5)
    rng = random.Random(7)
    notes = []
    grounded = getattr(args, "grounded", False)
    for (ticker, _acc), (year, chunks) in sorted(filings.items()):
        for style, template in (GROUNDED_STYLES if grounded else STYLES).items():
            for k in range(args.per_style):
                prompt = template.format(company=SHORT_NAMES[ticker], year=year)
                given = excerpts(chunks, rng) if grounded else ""
                if grounded:
                    prompt = f"{prompt}\n\nFILING EXCERPTS:\n{given}"
                # a varying seed so each sample is a different request, not a cached copy
                request = LLMRequest(
                    model=args.writer, system=SYSTEM, temperature=0.8, max_tokens=500,
                    prompt=f"{prompt}\n\nVariation seed: {rng.randrange(10**6)}. "
                           'Return JSON {"text": "..."}.',
                    json_schema=TEXT_SCHEMA,
                )  # fmt: skip
                try:
                    text = str(json.loads(client.complete(request).text)["text"]).strip()
                except (EmptyAnswerError, json.JSONDecodeError, KeyError, httpx.HTTPError):
                    continue
                note_id = f"{ticker}-{year}-{style}-{k}"
                notes.append(
                    {"id": note_id, "ticker": ticker, "year": year, "style": style,
                     "text": text, "writer": args.writer, "grounded": grounded, "excerpts": given}
                )  # fmt: skip
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / f"notes_{args.split}{getattr(args, 'tag', '')}.jsonl").write_text(
        "\n".join(json.dumps(n) for n in notes) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(notes)} notes by {args.writer}; cost ~${client.budget.spent_usd:.4f}")
    return 0


def run(args: argparse.Namespace) -> int:
    notes = [
        json.loads(line)
        for line in (DIR / f"notes_{args.split}{getattr(args, 'tag', '')}.jsonl")
        .read_text()
        .splitlines()
    ]
    meta = json.loads(Path(f"bench/generated/prose_{args.split}.meta.json").read_text("utf-8"))
    companies = json.loads(Path("bench/companies.json").read_text("utf-8"))
    ciks = {c["ticker"]: c["cik"] for c in companies}
    resolver = CompanyResolver(
        {c["ticker"]: [c["name"], SHORT_NAMES.get(c["ticker"], c["ticker"])] for c in companies}
    )
    index = build_index(FactStore("data/facts.sqlite"), ciks, meta["tickers"])
    filings = load_filings(Path("data/corpus"), meta["tickers"])
    source = FilingTextSource(filings, resolver, k=5)
    client = make_client([args.extractor, args.judge], args.max_cost)
    pipeline = Pipeline(
        LLMExtractor(client, args.extractor), FactBookSource(index, resolver),
        NumericVerifier(), RulePolicy(), consistency=ConsistencyChecker(resolver, index),
    )  # fmt: skip
    nli = NLIVerifier(entail_threshold=0.8, contradict_threshold=0.8)
    judge = DecomposingVerifier(source, LLMJudgeVerifier(client, args.judge))
    tau = getattr(args, "tau", None)
    cascade = None if tau is None else CascadeVerifier(nli, judge, tau=tau)

    def one(note: dict[str, Any]) -> dict[str, Any]:
        report = pipeline.validate(note["id"], note["text"])
        numeric = []
        for claim in report.claims:
            findings = [f for f in report.findings if f.claim_id == claim.id]
            primary = next((f for f in findings if f.verifier != "consistency"), None)
            numeric.append({
                "claim": claim.text, "amount": claim.source_cue, "metric": claim.metric,
                "period": claim.period,
                "label": primary.label.value if primary else "none",
                "diagnosis": str(primary.error_type) if primary and primary.error_type else None,
                "rationale": primary.rationale if primary else "",
                "inconsistent": any(f.verifier == "consistency" for f in findings),
            })  # fmt: skip
        company = SHORT_NAMES[note["ticker"]]
        lead = f"According to {company}'s annual report for fiscal {note['year']}: "
        sentences = [s for s in split_sentences(note["text"]) if len(s.split()) >= 6]
        prose: list[dict[str, str]] = []
        for s in sentences:
            claim = Claim(
                id=f"{note['id']}#{len(prose)}", text=lead + s, type=ClaimType.TEXTUAL,
                entity=company, period=f"fiscal {note['year']}",
            )  # fmt: skip
            evidence = source.retrieve(claim)
            first = nli.verify(claim, evidence)
            if cascade is not None:  # the production decision rule
                final = cascade.verify(claim, evidence).label
                excerpt = evidence[0].content[:300] if evidence else ""
                prose.append(
                    {"sentence": s, "nli": first.label.value, "final": final.value,
                     "top_passage": excerpt}
                )  # fmt: skip
                continue
            # The cascade: only NLI's "supported" is trusted (its "contradicted" fires on
            # merely unrelated text). A passed sentence goes to the judge to confirm; the rest
            # are simply not backed.
            final = FindingLabel.NOT_FOUND
            if first.label is FindingLabel.SUPPORTED:
                final = judge.verify(claim, evidence).label
            excerpt = evidence[0].content[:300] if evidence else ""
            prose.append(
                {"sentence": s, "nli": first.label.value, "final": final.value,
                 "top_passage": excerpt}
            )  # fmt: skip
        return {
            "note": note["id"], "ticker": note["ticker"], "year": note["year"],
            "verdict": report.verdict.decision.value, "numeric": numeric, "prose": prose,
            "issues": report.issues,
        }  # fmt: skip

    try:
        with ThreadPoolExecutor(max_workers=1) as pool:  # the local NLI model is not thread-safe
            results = list(pool.map(one, notes))
    except httpx.HTTPStatusError as exc:
        print(f"STOPPED: HTTP {exc.response.status_code}. Cached answers kept; rerun.")
        sys.exit(2)
    (DIR / f"results_{args.split}{getattr(args, 'tag', '')}.json").write_text(
        json.dumps(results, indent=1) + "\n", "utf-8"
    )

    n_claims = [c for r in results for c in r["numeric"]]
    labels = Counter(c["label"] for c in n_claims)
    sentences = [p for r in results for p in r["prose"]]
    print(f"{len(results)} notes; verdicts: {dict(Counter(r['verdict'] for r in results))}")
    print(f"numeric claims: {len(n_claims)} -> {dict(labels)}")
    contradicted = [c for c in n_claims if c["label"] == "contradicted"]
    diagnoses = dict(Counter(c["diagnosis"] for c in contradicted))
    print(f"  diagnoses of the contradicted ones: {diagnoses}")
    print(
        f"prose sentences: {len(sentences)} -> final {dict(Counter(p['final'] for p in sentences))}"
    )
    print(f"  NLI alone: {dict(Counter(p['nli'] for p in sentences))}")
    print(f"cost ~${client.budget.spent_usd:.4f}")
    return 0


def sheet(args: argparse.Namespace) -> int:
    results = json.loads(
        (DIR / f"results_{args.split}{getattr(args, 'tag', '')}.json").read_text("utf-8")
    )
    companies = {c["ticker"]: c for c in json.loads(Path("bench/companies.json").read_text())}
    rng = random.Random(11)
    numeric = [(r, c) for r in results for c in r["numeric"]]
    prose = [(r, p) for r in results for p in r["prose"]]

    def sample(items: list[Any], n: int) -> list[Any]:
        return rng.sample(items, min(n, len(items)))

    wrong = [x for x in numeric if x[1]["label"] == "contradicted"]
    right = [x for x in numeric if x[1]["label"] == "supported"]
    unknown = [x for x in numeric if x[1]["label"] not in ("contradicted", "supported")]
    pick_n = sample(wrong, 12) + sample(right, 5) + sample(unknown, 8)
    # sentences the local model passed (the only candidates for "backed"), then the rest
    passed = [x for x in prose if x[1]["nli"] == "supported"]
    rest = [x for x in prose if x[1]["nli"] != "supported"]
    pick_p = sample(passed, 8) + sample(rest, 25)
    lines = [
        "# Review sheet: real model-written notes about dev companies",
        "",
        "A model wrote each note from memory (no filing). For each line below, tick the box if",
        "OUR VERDICT IS RIGHT, leave it empty if it is wrong, and add a few words if unsure.",
        "Numbers: our verdict compares the figure with the value filed with the SEC (shown).",
        "Prose: judge whether the sentence is backed by the filing text shown (only a short",
        "excerpt is shown, so use the filing link if the excerpt is not enough).",
        "",
        "## Part 1: dollar figures",
        "",
    ]
    for r, c in pick_n:
        cik = companies[r["ticker"]]["cik"]
        link = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type=10-K"
        lines += [
            f'- [ ] **{r["ticker"]} fiscal {r["year"]}**: "{c["claim"][:200]}"',
            f"  - amount in the note: {c['amount']} | metric: {c['metric']}"
            f" | period: {c['period']}",
            f"  - our verdict: **{c['label']}**"
            + (f" ({c['diagnosis']})" if c["diagnosis"] else "")
            + (
                " and flagged as inconsistent with another figure in the note"
                if c["inconsistent"]
                else ""
            ),
            f"  - why: {c['rationale']}",
            f"  - filings: {link}",
            "",
        ]
    lines += ["## Part 2: sentences", ""]
    for r, p in pick_p:
        verdict = "backed by the filing" if p["final"] == "supported" else "NOT backed"
        lines += [
            f'- [ ] **{r["ticker"]} fiscal {r["year"]}**: "{p["sentence"]}"',
            f"  - our verdict: **{verdict}** (local model: {p['nli']}, final: {p['final']})",
            f"  - best filing excerpt: {p['top_passage'] or '(none found)'}",
            "",
        ]
    out = DIR / f"review_{args.split}{getattr(args, 'tag', '')}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}: {len(pick_n)} number claims and {len(pick_p)} sentences to review")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Real model-written notes")
    parser.add_argument("command", choices=["generate", "run", "sheet"])
    parser.add_argument("--split", default="dev")
    parser.add_argument("--writer", default="google/gemini-3.1-flash-lite")
    parser.add_argument("--tag", default="", help="suffix for file names, e.g. _mistral")
    parser.add_argument("--extractor", default="deepseek/deepseek-v4-flash")
    parser.add_argument("--judge", default="anthropic/claude-haiku-5.5")
    parser.add_argument("--grounded", action="store_true", help="hand the writer filing excerpts")
    parser.add_argument("--tau", type=float, default=None, help="use the production cascade")
    parser.add_argument("--per-style", type=int, default=3)
    parser.add_argument("--max-cost", type=float, default=1.0)
    args = parser.parse_args(argv)
    load_dotenv()
    return {"generate": generate, "run": run, "sheet": sheet}[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
