"""The production validator, assembled in one place so every caller measures the same thing.

Settings (experiments 0012 and 0013):
  figures   extractor -> filed value, exact; a scope question before anything is called wrong
  text      judge (strict, part by part) against retrieved filing passages; no local pre-filter
  decision  worst claim decides; every decision goes on the audit log
"""

from __future__ import annotations

import json
from pathlib import Path

from assay.bench.generate import SHORT_NAMES, build_index
from assay.bench.generate_prose import load_filings
from assay.core.audit import AuditLog
from assay.evidence.xbrl import FactStore
from assay.extract.extractor import LLMExtractor
from assay.llm import LLMClient
from assay.pipeline import Pipeline
from assay.policy.rules import RulePolicy
from assay.validator import Validator
from assay.verify.consistency import ConsistencyChecker
from assay.verify.numeric import CompanyResolver, FactBookSource, NumericVerifier
from assay.verify.scope import ScopeCheck, ScopedNumericVerifier
from assay.verify.textual import DecomposingVerifier, FilingTextSource, LLMJudgeVerifier

EXTRACTOR = "deepseek/deepseek-v4-flash"
JUDGE = "anthropic/claude-haiku-5.5"
POLICY_VERSION = "rule-v1+scope+text-fallback"


def build_validator(
    client: LLMClient,
    tickers: list[str],
    audit: AuditLog | None = None,
    extractor: str = EXTRACTOR,
    judge: str = JUDGE,
    root: Path = Path("."),
) -> Validator:
    companies = json.loads((root / "bench/companies.json").read_text("utf-8"))
    ciks = {c["ticker"]: c["cik"] for c in companies}
    resolver = CompanyResolver(
        {c["ticker"]: [c["name"], SHORT_NAMES.get(c["ticker"], c["ticker"])] for c in companies}
    )
    index = build_index(FactStore(str(root / "data/facts.sqlite")), ciks, tickers)
    source = FilingTextSource(load_filings(root / "data/corpus", tickers), resolver, k=5)
    scope = ScopeCheck(client, judge)
    numeric = Pipeline(
        LLMExtractor(client, extractor),
        FactBookSource(index, resolver),
        ScopedNumericVerifier(NumericVerifier(), scope),
        RulePolicy(),
        consistency=ConsistencyChecker(resolver, index),
        scope=scope,
    )
    prose = DecomposingVerifier(source, LLMJudgeVerifier(client, judge))
    return Validator(
        numeric,
        source,
        prose,
        RulePolicy(POLICY_VERSION),
        audit,
        versions={"extractor": extractor, "judge": judge, "local_filter": "none"},
    )
