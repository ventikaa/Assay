import json
import tempfile
from pathlib import Path

from assay.core.audit import GENESIS, AuditLog, canonical, entry_hash, text_hash
from assay.core.types import Claim, ClaimType, Evidence, Finding, FindingLabel
from assay.verify.cascade import CascadeVerifier

# ---------------- audit log ----------------


def log_with(n: int = 4) -> tuple[AuditLog, Path]:
    path = Path(tempfile.mkdtemp()) / "audit.jsonl"
    log = AuditLog(path)
    for i in range(n):
        log.append(
            {
                "output": f"o{i}",
                "verdict": "pass" if i % 2 else "flag",
                "input_sha256": text_hash(f"t{i}"),
            }
        )
    return log, path


def test_an_untouched_log_verifies_and_counts_its_entries() -> None:
    _, path = log_with(5)
    result = AuditLog.verify(path)
    assert result.ok and result.entries == 5


def test_each_entry_links_to_the_one_before_it() -> None:
    _, path = log_with(3)
    entries = [json.loads(line) for line in path.read_text().splitlines()]
    assert entries[0]["prev_hash"] == GENESIS
    assert entries[1]["prev_hash"] == entries[0]["hash"]
    assert entries[2]["hash"] == entry_hash(
        2, entries[2]["ts"], entries[1]["hash"], entries[2]["record"]
    )


def test_changing_a_verdict_in_the_middle_is_detected_at_that_entry() -> None:
    _, path = log_with(5)
    lines = path.read_text().splitlines()
    entry = json.loads(lines[2])
    entry["record"]["verdict"] = "pass"  # someone quietly turns a flag into a pass
    lines[2] = canonical(entry)
    path.write_text("\n".join(lines) + "\n")
    result = AuditLog.verify(path)
    assert not result.ok and result.first_bad_seq == 2 and "hash" in result.reason


def test_deleting_an_entry_is_detected() -> None:
    _, path = log_with(5)
    lines = path.read_text().splitlines()
    del lines[1]
    path.write_text("\n".join(lines) + "\n")
    result = AuditLog.verify(path)
    assert not result.ok and result.first_bad_seq == 2  # entry numbers no longer run 0, 1, 2...


def test_reordering_entries_is_detected() -> None:
    _, path = log_with(4)
    lines = path.read_text().splitlines()
    lines[1], lines[2] = lines[2], lines[1]
    path.write_text("\n".join(lines) + "\n")
    assert not AuditLog.verify(path).ok


def test_cutting_entries_off_the_end_is_only_caught_with_the_remembered_head() -> None:
    log, path = log_with(4)
    head = log.head()
    lines = path.read_text().splitlines()[:-1]
    path.write_text("\n".join(lines) + "\n")
    assert AuditLog.verify(path).ok  # the chain alone cannot see a missing tail
    assert not AuditLog.verify(path, expected_head=head).ok  # a stored head can


def test_a_rewritten_chain_that_is_internally_consistent_still_differs_from_the_stored_head() -> (
    None
):
    log, path = log_with(3)
    head = log.head()
    forged = AuditLog(Path(tempfile.mkdtemp()) / "forged.jsonl")
    for i in range(3):
        forged.append({"output": f"o{i}", "verdict": "pass"})
    assert AuditLog.verify(forged.path).ok  # internally fine
    assert not AuditLog.verify(forged.path, expected_head=head).ok  # but not the original


def test_a_reopened_log_continues_the_chain() -> None:
    _, path = log_with(2)
    AuditLog(path).append({"output": "later"})
    result = AuditLog.verify(path)
    assert result.ok and result.entries == 3


def test_raw_text_is_stored_only_as_a_hash() -> None:
    assert text_hash("secret text") != "secret text" and len(text_hash("secret text")) == 64


# ---------------- cascade ----------------


class Fixed:
    def __init__(self, label: FindingLabel, score: float) -> None:
        self.name = "fixed"
        self.label, self.score, self.calls = label, score, 0

    def verify(self, claim: Claim, evidence: object) -> Finding:
        self.calls += 1
        return Finding(
            claim_id=claim.id,
            verifier="fixed",
            label=self.label,
            score=self.score,
            rationale=f"said {self.label.value}",
        )


CLAIM = Claim(id="c", text="Claim: Sales rose.", type=ClaimType.TEXTUAL, entity="A", period=None)
EVIDENCE = [Evidence(id="e", kind="text", content="x")]


def test_below_the_threshold_the_judge_is_never_called_and_nothing_is_contradicted() -> None:
    local, judge = Fixed(FindingLabel.CONTRADICTED, 0.30), Fixed(FindingLabel.SUPPORTED, 1.0)
    out = CascadeVerifier(local, judge, tau=0.5).verify(CLAIM, EVIDENCE)
    assert out.label is FindingLabel.NOT_FOUND  # local "contradicted" is not trusted
    assert judge.calls == 0 and "route: local" in out.rationale


def test_at_or_above_the_threshold_the_judge_decides() -> None:
    for judge_label in (FindingLabel.SUPPORTED, FindingLabel.CONTRADICTED, FindingLabel.NOT_FOUND):
        local, judge = Fixed(FindingLabel.SUPPORTED, 0.80), Fixed(judge_label, 0.9)
        cascade = CascadeVerifier(local, judge, tau=0.5)
        assert cascade.verify(CLAIM, EVIDENCE).label is judge_label
        assert judge.calls == 1


def test_it_reports_how_often_the_judge_was_needed() -> None:
    cascade = CascadeVerifier(
        Fixed(FindingLabel.SUPPORTED, 0.7), Fixed(FindingLabel.SUPPORTED, 1.0), tau=0.6
    )
    cascade.verify(CLAIM, EVIDENCE)
    cascade.local = Fixed(FindingLabel.SUPPORTED, 0.2)
    cascade.verify(CLAIM, EVIDENCE)
    assert cascade.share_sent_to_judge == 0.5
