import json
from pathlib import Path

from assay.bench import ALIAS_TABLE_VERSION, alias_table_fingerprint

LOCK = Path(__file__).resolve().parents[2] / "bench" / "alias_table.lock"


def test_alias_table_matches_the_frozen_lock() -> None:
    """Fails if the alias table was edited after the freeze (decision 0003).

    If the change is deliberate: bump ALIAS_TABLE_VERSION, write a decision record
    explaining why, log it as a deviation, and regenerate the lock file.
    """
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    assert lock["version"] == ALIAS_TABLE_VERSION
    assert lock["fingerprint"] == alias_table_fingerprint()


def test_fingerprint_is_stable_between_calls() -> None:
    assert alias_table_fingerprint() == alias_table_fingerprint()
