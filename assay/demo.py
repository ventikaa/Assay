"""A small end-to-end demonstration: real notes in, decisions and an audit log out.

    python -m assay.demo --notes 8

Uses the threshold chosen on calibration (results/phase4/thresholds.json), runs the whole
validator on some of the model-written notes in bench/real/, prints each decision with
the reasons, then verifies the audit log and shows that editing it is detected.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from assay.bench.generate import SHORT_NAMES, build_index
from assay.bench.generate_prose import load_filings
from assay.config import load_dotenv
from assay.core.audit import AuditLog
from assay.core.types import FindingLabel
from assay.eval.real_outputs import make_client
from assay.evidence.xbrl import FactStore
from assay.extract.extractor import LLMExtractor
from assay.pipeline import Pipeline
from assay.policy.rules import RulePolicy
from assay.validator import Validator
from assay.verify.cascade import CascadeVerifier
from assay.verify.consistency import ConsistencyChecker
from assay.verify.local import NLIVerifier
from assay.verify.numeric import CompanyResolver, FactBookSource, NumericVerifier
from assay.verify.textual import DecomposingVerifier, FilingTextSource, LLMJudgeVerifier


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the validator on real notes")
    parser.add_argument("--notes", type=int, default=8)
    parser.add_argument("--extractor", default="deepseek/deepseek-v4-flash")
    parser.add_argument("--judge", default="anthropic/claude-haiku-5.5")
    parser.add_argument("--audit", type=Path, default=Path("results/phase4/demo_audit.jsonl"))
    parser.add_argument("--max-cost", type=float, default=1.0)
    args = parser.parse_args(argv)
    load_dotenv()

    config = json.loads(Path("results/phase4/thresholds.json").read_text("utf-8"))["production"]
    tau = float(config["tau"])
    companies = json.loads(Path("bench/companies.json").read_text("utf-8"))
    ciks = {c["ticker"]: c["cik"] for c in companies}
    resolver = CompanyResolver(
        {c["ticker"]: [c["name"], SHORT_NAMES.get(c["ticker"], c["ticker"])] for c in companies}
    )
    meta = json.loads(Path("bench/generated/prose_dev.meta.json").read_text("utf-8"))
    index = build_index(FactStore("data/facts.sqlite"), ciks, meta["tickers"])
    source = FilingTextSource(load_filings(Path("data/corpus"), meta["tickers"]), resolver, k=5)
    client = make_client([args.extractor, args.judge], args.max_cost)

    numeric = Pipeline(
        LLMExtractor(client, args.extractor), FactBookSource(index, resolver),
        NumericVerifier(), RulePolicy(), consistency=ConsistencyChecker(resolver, index),
    )  # fmt: skip
    cascade = CascadeVerifier(
        NLIVerifier(), DecomposingVerifier(source, LLMJudgeVerifier(client, args.judge)), tau
    )
    if args.audit.exists():
        args.audit.unlink()
    audit = AuditLog(args.audit)
    validator = Validator(
        numeric, source, cascade, RulePolicy(f"rule-v1+tau={tau}"), audit,
        versions={"tau": tau, "judge": args.judge, "extractor": args.extractor,
                  "calibrated_on": "calibration companies, alpha=0.05"},
    )  # fmt: skip

    notes = [
        json.loads(line) for line in Path("bench/real/notes_dev.jsonl").read_text().splitlines()
    ]
    step = max(1, len(notes) // args.notes)
    chosen = notes[::step][: args.notes]
    decisions: Counter[str] = Counter()
    for note in chosen:
        company = SHORT_NAMES[note["ticker"]]
        out = validator.validate(
            note["id"], note["text"], company=company, fiscal_year=note["year"]
        )
        decisions[out.verdict.decision.value] += 1
        findings = [*out.numeric.findings, *out.prose]
        by_label = Counter(f.label.value for f in findings)
        worst = next((f for f in findings if f.label is FindingLabel.CONTRADICTED), None) or next(
            (f for f in findings if f.label is not FindingLabel.SUPPORTED), None
        )
        reason = worst.rationale[:90] if worst else "all backed"
        verdict = out.verdict.decision.value.upper()
        print(f"{note['id']:28s} -> {verdict:5s} {dict(by_label)} | e.g. {reason}")
    share = cascade.share_sent_to_judge
    print(f"\ndecisions: {dict(decisions)} | judge needed for {share:.0%} of prose sentences "
          f"| cost ~${client.budget.spent_usd:.4f}")  # fmt: skip

    head = audit.head()
    result = AuditLog.verify(args.audit, expected_head=head)
    status = "OK" if result.ok else "BROKEN"
    print(f"audit log: {status}, {result.entries} entries; head {head[:16]}...")
    # tamper: quietly turn the first recorded decision into a pass, on a copy
    lines = args.audit.read_text().splitlines()
    forged = json.loads(lines[0])
    forged["record"]["decision"] = "pass"
    copy = args.audit.with_name("demo_audit_tampered.jsonl")
    copy.write_text(
        "\n".join([json.dumps(forged, sort_keys=True, separators=(",", ":")), *lines[1:]]) + "\n"
    )
    bad = AuditLog.verify(copy)
    state = "OK" if bad.ok else f"BROKEN at entry {bad.first_bad_seq}"
    print(f"after editing entry 0 in a copy: {state} ({bad.reason})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
