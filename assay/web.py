"""A local page for trying the validator: paste a note, see each sentence judged.

    python -m assay.web            then open http://127.0.0.1:8765

Local only (binds to 127.0.0.1), standard library only. Each check costs a fraction of a
cent in model calls; the server stops spending at --max-cost.
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from typing import Any

from assay.bench.generate import SHORT_NAMES
from assay.bench.generate_prose import load_filings
from assay.build import EXTRACTOR, JUDGE, build_validator
from assay.config import load_dotenv
from assay.core.audit import AuditLog
from assay.core.types import FindingLabel
from assay.eval.real_outputs import make_client
from assay.validator import Validator, ValidatorReport

MAX_CHARS = 4000


def rows(report: ValidatorReport, passages: dict[str, str]) -> list[dict[str, Any]]:
    """One row per thing that was decided, in plain words."""
    claims = {c.id: c for c in report.numeric.claims}
    out: list[dict[str, Any]] = []
    for f in report.numeric.findings:
        claim = claims.get(f.claim_id)
        if claim is None or (f.claim_id in report.resolved and f.label is FindingLabel.NOT_FOUND):
            continue
        out.append(
            {
                "kind": "figure",
                "text": claim.text,
                "focus": claim.source_cue,
                "label": f.label.value,
                "why": f.rationale,
                "evidence": "",
            }
        )
    for sentence, f in zip(report.sentences, report.prose, strict=True):
        found = next((passages[i] for i in f.evidence_ids if i in passages), "")
        out.append(
            {
                "kind": "sentence",
                "text": sentence,
                "focus": None,
                "label": f.label.value,
                "why": f.rationale,
                "evidence": found[:900],
            }
        )
    return out


PAGE = Path(__file__).with_name("web.html")


def serve(
    validator: Validator, companies: dict[str, list[int]], passages: dict[str, str], port: int
) -> ThreadingHTTPServer:
    lock = Lock()  # one check at a time: the audit chain must not interleave

    class Handler(BaseHTTPRequestHandler):
        def send(self, code: int, body: bytes, kind: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def reply(self, code: int, data: Any) -> None:
            self.send(code, json.dumps(data).encode(), "application/json")

        def do_GET(self) -> None:  # noqa: N802
            if self.path == "/":
                self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/companies":
                self.reply(200, {SHORT_NAMES[t]: years for t, years in companies.items()})
            else:
                self.reply(404, {"error": "not found"})

        def do_POST(self) -> None:  # noqa: N802
            # a page on another site must not be able to spend money through this server
            host = self.headers.get("Host", "").split(":")[0]
            if (
                host not in ("127.0.0.1", "localhost")
                or self.headers.get("Content-Type") != "application/json"
            ):
                self.reply(403, {"error": "local JSON requests only"})
                return
            if self.path != "/check":
                self.reply(404, {"error": "not found"})
                return
            try:
                length = min(int(self.headers.get("Content-Length", 0)), 20_000)
                body = json.loads(self.rfile.read(length))
                text = str(body["text"]).strip()[:MAX_CHARS]
                company, year = str(body["company"]), int(body["year"])
                if not text:
                    raise ValueError("empty text")
            except (ValueError, KeyError, TypeError):
                self.reply(400, {"error": "send text, company and year"})
                return
            try:
                with lock:
                    report = validator.validate(
                        f"web-{uuid.uuid4().hex[:8]}", text, company=company, fiscal_year=year
                    )
            except Exception as exc:  # shown to the local user instead of a dropped connection
                self.reply(500, {"error": f"check failed: {type(exc).__name__}: {exc}"})
                return
            entry = report.audit_entry or {}
            self.reply(
                200,
                {
                    "decision": report.verdict.decision.value,
                    "rows": rows(report, passages),
                    "audit": str(entry.get("hash", ""))[:16],
                },
            )

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local demo page")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8765")))
    parser.add_argument("--max-cost", type=float, default=0.5)
    args = parser.parse_args(argv)
    load_dotenv()
    tickers = sorted(p.stem for p in Path("data/corpus").glob("*.jsonl") if p.stem in SHORT_NAMES)
    client = make_client([EXTRACTOR, JUDGE], args.max_cost)
    audit = AuditLog(Path(tempfile.mkdtemp()) / "web_audit.jsonl")
    validator = build_validator(client, tickers, audit)
    companies: dict[str, list[int]] = {}
    passages: dict[str, str] = {}
    for (ticker, _), (year, chunks) in load_filings(Path("data/corpus"), tickers).items():
        companies.setdefault(ticker, []).append(year)
        passages.update({c.id: c.text for c in chunks})
    companies = {t: sorted(set(y), reverse=True) for t, y in sorted(companies.items())}
    server = serve(validator, companies, passages, args.port)
    print(f"open http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
