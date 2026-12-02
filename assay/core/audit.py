"""A tamper-evident record of every decision.

Each entry holds the decision and the hash of the entry before it, and is itself hashed:

    hash_n = SHA-256( canonical_json( seq, time, prev_hash = hash_(n-1), record ) )

Change, delete, insert or reorder any entry and every later hash stops matching, so
`verify` finds the first broken entry. This makes tampering VISIBLE, not impossible: someone
who can rewrite the whole file can rebuild the chain. Two protections against that:
  * keep the latest hash somewhere else (`head()`), and pass it to `verify(expected_head=...)`
    so cutting entries off the END is also detected;
  * the file is append-only by convention here; real use would add file permissions or
    write-once storage.

Raw text is not stored by default: only its SHA-256, so the log can be shared without
exposing the content. The record can later be re-checked against the original text.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

GENESIS = "0" * 64


def canonical(obj: Any) -> str:
    """One fixed way to write data as text, so equal data always hashes the same."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def entry_hash(seq: int, ts: float, prev_hash: str, record: dict[str, Any]) -> str:
    body = canonical({"seq": seq, "ts": ts, "prev_hash": prev_hash, "record": record})
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class VerifyResult:
    ok: bool
    entries: int
    first_bad_seq: int | None = None
    reason: str = ""


class AuditLog:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._seq, self._prev = self._resume()

    def _resume(self) -> tuple[int, str]:
        if not self.path.exists():
            return 0, GENESIS
        last = None
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                last = json.loads(line)
        return (last["seq"] + 1, last["hash"]) if last else (0, GENESIS)

    def head(self) -> str:
        """The latest hash. Store it somewhere the log's writer cannot change."""
        return self._prev

    def append(self, record: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            ts = round(time.time(), 3)
            h = entry_hash(self._seq, ts, self._prev, record)
            entry = {
                "seq": self._seq,
                "ts": ts,
                "prev_hash": self._prev,
                "record": record,
                "hash": h,
            }
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(canonical(entry) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
            self._seq, self._prev = self._seq + 1, h
            return entry

    @staticmethod
    def verify(path: str | Path, expected_head: str | None = None) -> VerifyResult:
        prev, count = GENESIS, 0
        file = Path(path)
        if not file.exists():
            return VerifyResult(False, 0, None, "file not found")
        for line_no, line in enumerate(file.read_text(encoding="utf-8").splitlines()):
            if not line.strip():
                continue
            try:
                e = json.loads(line)
                seq, ts, p, record, h = e["seq"], e["ts"], e["prev_hash"], e["record"], e["hash"]
            except (json.JSONDecodeError, KeyError):
                return VerifyResult(False, count, line_no, "entry is not readable")
            if seq != count:
                return VerifyResult(False, count, seq, f"expected entry {count}, found {seq}")
            if p != prev:
                return VerifyResult(False, count, seq, "does not follow the entry before it")
            if entry_hash(seq, ts, p, record) != h:
                return VerifyResult(False, count, seq, "contents do not match their hash")
            prev, count = h, count + 1
        if expected_head is not None and prev != expected_head:
            return VerifyResult(False, count, count, "the log does not end at the expected hash")
        return VerifyResult(True, count)


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Verify a hash-chained audit log")
    parser.add_argument("path", type=Path)
    parser.add_argument("--expected-head", default=None)
    args = parser.parse_args(argv)
    result = AuditLog.verify(args.path, args.expected_head)
    if result.ok:
        print(f"OK: {result.entries} entries, chain intact")
        return 0
    print(
        f"BROKEN at entry {result.first_bad_seq}: {result.reason} ({result.entries} good before it)"
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
