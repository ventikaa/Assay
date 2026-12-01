"""Tiny `.env` loader (no extra dependency).

Reads KEY=VALUE lines from a file and puts them in the environment, so API keys
can live in a git-ignored `.env` file instead of your shell history or the code.
Existing environment variables win, so a real shell setting is never overwritten.
Values are never printed.
"""

from __future__ import annotations

import os
from pathlib import Path


def load_dotenv(path: str | Path = ".env") -> list[str]:
    """Load variables from `path`. Returns the names that were set (never the values)."""
    file = Path(path)
    if not file.exists():
        return []
    loaded: list[str] = []
    for raw in file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, _, value = line.partition("=")
        name = name.strip()
        value = value.strip().strip('"').strip("'")
        if name and value and name not in os.environ:
            os.environ[name] = value
            loaded.append(name)
    return loaded
