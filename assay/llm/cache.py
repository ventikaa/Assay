"""Disk cache for model calls.

Why: calling a model costs money and its answers vary. Saving every answer by a
fingerprint of the request makes runs repeatable (same request -> same saved
answer), free to rerun, and lets tests run offline.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any


def canonical_json(payload: dict[str, Any]) -> str:
    """One fixed way to write a dict as text: sorted keys, no extra spaces.

    Two dicts with the same content always produce the same string, so they
    always produce the same fingerprint.
    """
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def cache_key(payload: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


class DiskCache:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        return self.root / f"{key}.json"

    def get(self, key: str) -> dict[str, Any] | None:
        path = self._path(key)
        if not path.exists():
            return None
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None  # a corrupt file is treated as a miss, never as an answer
        return loaded if isinstance(loaded, dict) else None

    def put(self, key: str, value: dict[str, Any]) -> None:
        """Write atomically: write a temp file, then rename it into place.

        A crash mid-write can then never leave a half-written cache entry.
        """
        fd, tmp_name = tempfile.mkstemp(dir=self.root, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(canonical_json(value))
            os.replace(tmp_name, self._path(key))
        except BaseException:
            Path(tmp_name).unlink(missing_ok=True)
            raise
