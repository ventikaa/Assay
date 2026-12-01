"""Core data types shared by every part of Assay.

These are the "nouns" of the system: what a claim is, what evidence is, what a
verifier reports about a claim, and what the final decision looks like.
All models are immutable (frozen) so a value cannot change after it is checked.
"""

from __future__ import annotations

import hashlib
from decimal import Decimal
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ClaimType(StrEnum):
    NUMERIC = "numeric"  # the value of a metric: "revenue was $4.2B"
    DERIVED = "derived"  # computed from other values: growth, margin, ratio
    TEMPORAL = "temporal"  # dates and periods
    ENTITY = "entity"  # who something is attributed to
    TEXTUAL = "textual"  # a qualitative statement checked against prose
    UNVERIFIABLE = "unverifiable"  # opinion or forecast: no source can settle it


class FindingLabel(StrEnum):
    SUPPORTED = "supported"
    CONTRADICTED = "contradicted"  # evidence exists and disagrees
    NOT_FOUND = "not_found"  # no evidence found (NOT the same as contradicted)
    AMBIGUOUS = "ambiguous"  # several candidate facts disagree with each other
    UNVERIFIABLE = "unverifiable"


class Decision(StrEnum):
    PASS = "pass"
    FLAG = "flag"
    BLOCK = "block"


class ErrorType(StrEnum):
    """Ground-truth error categories used by the benchmark generator."""

    INCORRECT_NUMBER = "incorrect_number"
    TEMPORAL_ERROR = "temporal_error"
    MISATTRIBUTION = "misattribution"
    FABRICATED_FACT = "fabricated_fact"
    UNSUPPORTED_INFERENCE = "unsupported_inference"
    CONTRADICTED_BY_SOURCE = "contradicted_by_source"
    INTERNAL_INCONSISTENCY = "internal_inconsistency"


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Span(_Frozen):
    """Character range of a claim inside the agent's output text."""

    start: int = Field(ge=0)
    end: int = Field(ge=0)

    @model_validator(mode="after")
    def _end_after_start(self) -> Span:
        if self.end < self.start:
            raise ValueError("span end must be >= start")
        return self


class Claim(_Frozen):
    """One small, independently checkable statement pulled from an output.

    `value` is always normalised to base units (dollars, shares, a fraction for
    percentages), never floating point: money uses Decimal for exact arithmetic.
    `rounding_unit` is the size of the last digit the author wrote, in base units.
    "$4.2 billion" -> value 4_200_000_000, rounding_unit 100_000_000, so any true
    value within half a rounding unit of the claim counts as a match.
    """

    id: str
    text: str
    span: Span | None = None
    type: ClaimType
    entity: str | None = None
    metric: str | None = None
    period: str | None = None
    unit: str | None = None
    value: Decimal | None = None
    rounding_unit: Decimal | None = Field(default=None, gt=0)
    source_cue: str | None = None


class Evidence(_Frozen):
    """A piece of material a claim can be checked against."""

    id: str
    kind: Literal["xbrl", "text"]
    content: str
    locator: dict[str, str] = Field(default_factory=dict)  # e.g. accession, section

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.content.encode("utf-8")).hexdigest()


class Finding(_Frozen):
    """What one verifier concluded about one claim."""

    claim_id: str
    verifier: str
    label: FindingLabel
    score: float = Field(ge=0.0, le=1.0)  # probability the claim is supported
    evidence_ids: tuple[str, ...] = ()
    rationale: str = ""
    error_type: ErrorType | None = None


class Verdict(_Frozen):
    """The final decision for a whole output."""

    decision: Decision
    output_risk: float = Field(ge=0.0, le=1.0)
    findings: tuple[Finding, ...] = ()
    thresholds_version: str = "uncalibrated"
