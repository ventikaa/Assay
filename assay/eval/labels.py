"""Hand labels for real notes: the answer key that generated claims cannot give.

    python -m assay.eval.labels sample     pick sentences (no verdicts in the file)
    python -m assay.eval.labels serve      label them in the browser, saved on every click
    python -m assay.eval.labels score      compare the labels with the saved verdicts

Blind by construction: `sample` writes only the sentence, the company and the passages the
writer was given. The verifier's verdicts stay in the results file until `score`. The
sample is a uniform random draw, so the rates describe these notes without reweighting.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from assay.bench.generate import SHORT_NAMES
from assay.eval.baseline import rates, sentence_status

NOTES = [Path(f"bench/real/notes_fresh_grounded_{w}.jsonl") for w in ("gemini", "mistral")]
RESULTS = Path("results/fresh/grounded.json")
SAMPLE = Path("bench/real/label_sample.json")
LABELS = Path("bench/real/labels.json")
CHOICES = ("supported", "conflicts", "not_in_filing", "unsure")
PAGE = Path(__file__).with_name("labels.html")


def read_notes(files: list[Path]) -> list[dict[str, Any]]:
    return [json.loads(line) for f in files for line in f.read_text("utf-8").splitlines() if line]


def verdicts(
    notes: list[dict[str, Any]], results: list[dict[str, Any]]
) -> dict[tuple[str, str, str], bool]:
    """(note, writer, sentence) -> did the validator pass it?"""
    decided = {(r["note"], r["writer"]): r for r in results}
    return {
        (n["id"], n["writer"], sentence): passed
        for n in notes
        for sentence, passed in sentence_status(n, decided[(n["id"], n["writer"])])
    }


def sample(
    notes: list[dict[str, Any]], results: list[dict[str, Any]], size: int, seed: int
) -> list[dict[str, Any]]:
    keys = sorted(verdicts(notes, results))
    picked = random.Random(seed).sample(keys, min(size, len(keys)))
    by_note = {(n["id"], n["writer"]): n for n in notes}
    items = []
    for i, (note_id, writer, sentence) in enumerate(picked):
        note = by_note[(note_id, writer)]
        items.append(
            {
                "id": f"L{i:03d}",
                "note": note_id,
                "writer": writer,
                "company": SHORT_NAMES[note["ticker"]],
                "asked_year": note["year"],
                "sentence": sentence,
                "whole_note": note["text"],
                "passages": note["excerpts"],
            }
        )
    return items


def score(
    items: list[dict[str, Any]],
    labels: dict[str, dict[str, str]],
    passed: dict[tuple[str, str, str], bool],
) -> dict[str, Any]:
    pairs: list[tuple[bool, bool]] = []
    counts: Counter[str] = Counter()
    disagreements: list[dict[str, Any]] = []
    for item in items:
        choice = labels.get(item["id"], {}).get("label")
        counts[choice or "unlabelled"] += 1
        if choice not in CHOICES or choice == "unsure":
            continue
        fine = choice == "supported"
        said = passed[(item["note"], item["writer"], item["sentence"])]
        pairs.append((fine, said))
        if fine != said:
            disagreements.append(
                {"id": item["id"], "you": choice, "assay_passed": said, "text": item["sentence"]}
            )
    return {"labels": dict(counts), "assay": rates(pairs), "disagreements": disagreements}


def serve(items: list[dict[str, Any]], path: Path, port: int) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def send(self, code: int, body: bytes, kind: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def reply(self, code: int, data: Any) -> None:
            self.send(code, json.dumps(data).encode(), "application/json")

        def local(self) -> bool:
            return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

        def do_GET(self) -> None:  # noqa: N802
            if not self.local():
                self.reply(403, {"error": "local requests only"})
            elif self.path == "/":
                self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/items":
                saved = json.loads(path.read_text("utf-8")) if path.exists() else {}
                self.reply(200, {"items": items, "labels": saved})
            else:
                self.reply(404, {"error": "not found"})

        def do_POST(self) -> None:  # noqa: N802
            if not self.local() or self.headers.get("Content-Type") != "application/json":
                self.reply(403, {"error": "local JSON requests only"})
                return
            try:
                length = min(int(self.headers.get("Content-Length", 0)), 5_000)
                body = json.loads(self.rfile.read(length))
                item, choice = str(body["id"]), str(body["label"])
                note = str(body.get("comment", ""))[:500]
                if item not in {i["id"] for i in items} or choice not in CHOICES:
                    raise ValueError("unknown item or label")
            except (ValueError, KeyError, TypeError):
                self.reply(400, {"error": "send id and label"})
                return
            saved = json.loads(path.read_text("utf-8")) if path.exists() else {}
            saved[item] = {"label": choice, "comment": note}
            draft = path.with_suffix(".tmp")
            draft.write_text(json.dumps(saved, indent=1) + "\n", encoding="utf-8")
            draft.replace(path)  # never leaves a half-written answer key
            self.reply(200, {"done": len(saved)})

    # single-threaded on purpose: two saves can never overwrite each other
    class Server(ThreadingHTTPServer):
        def process_request(self, request: Any, client_address: Any) -> None:
            self.finish_request(request, client_address)
            self.shutdown_request(request)

    return Server(("127.0.0.1", port), Handler)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hand-label sentences from real notes")
    parser.add_argument("command", choices=["sample", "serve", "score"])
    parser.add_argument("--size", type=int, default=100)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--port", type=int, default=8767)
    args = parser.parse_args(argv)
    if args.command == "sample":
        if LABELS.exists():
            print(f"{LABELS} already holds labels; not replacing the sample under them")
            return 1
        notes = read_notes(NOTES)
        items = sample(notes, json.loads(RESULTS.read_text("utf-8")), args.size, args.seed)
        SAMPLE.write_text(json.dumps(items, indent=1) + "\n", encoding="utf-8")
        print(f"{len(items)} sentences from {len(notes)} notes -> {SAMPLE}")
        return 0
    items = json.loads(SAMPLE.read_text("utf-8"))
    if args.command == "serve":
        server = serve(items, LABELS, args.port)
        print(f"open http://127.0.0.1:{args.port}", flush=True)
        server.serve_forever()
        return 0
    if not LABELS.exists():
        print("no labels yet: run `python -m assay.eval.labels serve`")
        return 1
    passed = verdicts(read_notes(NOTES), json.loads(RESULTS.read_text("utf-8")))
    report = score(items, json.loads(LABELS.read_text("utf-8")), passed)
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
