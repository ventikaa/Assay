"""The three interfaces everything else plugs into.

A `Protocol` describes the shape of an object ("it has a method called verify
that takes X and returns Y") without forcing inheritance. Any class with the
right methods qualifies. That is what lets you swap a verifier, an evidence
source or a policy without touching the rest of the code.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

from assay.core.types import Claim, Evidence, Finding, Verdict


@runtime_checkable
class EvidenceSource(Protocol):
    """Finds material relevant to a claim."""

    def retrieve(self, claim: Claim) -> list[Evidence]: ...


@runtime_checkable
class Verifier(Protocol):
    """Judges one claim against evidence."""

    name: str

    def verify(self, claim: Claim, evidence: Sequence[Evidence]) -> Finding: ...


@runtime_checkable
class Policy(Protocol):
    """Turns all findings for an output into a final decision."""

    def decide(self, findings: Sequence[Finding]) -> Verdict: ...
