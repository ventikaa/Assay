"""Prose-claim benchmark: sentences from real filings, with exact labels.

Each claim reads  "According to <Company>'s annual report for fiscal <FY>: <sentence>"
and is one of:
  supported      a real sentence from that filing, unchanged
  contradicted   a real sentence with exactly ONE direction word flipped
                 ("increased" -> "decreased"), so it says the opposite
  unsupported    a real sentence from ANOTHER company's filing, attributed to this
                 one, kept only if nothing similar exists in the target filing

Why these labels are trustworthy: the label comes from how the claim was made, not
from a model's opinion. Limits: the contradiction type is one kind of contradiction
(direction flips); the unsupported type is "true elsewhere, absent here".
"""

from __future__ import annotations

import json
import random
import re
from dataclasses import asdict, dataclass, field
from decimal import Decimal, InvalidOperation
from functools import partial
from pathlib import Path

from assay.corpus.filings import Chunk, split_sentences

FLIPS = {
    "increased": "decreased",
    "decreased": "increased",
    "higher": "lower",
    "lower": "higher",
    "rose": "fell",
    "fell": "rose",
    "grew": "declined",
    "declined": "grew",
    "improved": "worsened",
    "worsened": "improved",
}
# any of these makes a flip unclean (the sentence has other direction-bearing words)
DIRECTION_WORDS = set(FLIPS) | {
    "increase", "increases", "decrease", "decreases", "decline", "declines", "growth",
    "reduced", "reduction", "offset", "partially", "mostly", "up", "down", "gain", "loss",
    "favorable", "unfavorable", "positive", "negative", "benefit", "impact", "impacts",
}  # fmt: skip
MODALS = {
    "may", "could", "might", "would", "should", "can", "if", "expect", "expects", "expected",
    "anticipate", "anticipates", "believe", "believes", "plan", "plans", "intend", "intends",
}  # fmt: skip
_BAD_START = re.compile(
    r"^(This|These|That|Those|It|Such|Its|The following|As a result|Additionally|"
    r"In addition|However|Also|See|Refer|Note)\b"
)
_WORD = re.compile(r"[A-Za-z']+")
_FOOTNOTE = re.compile(r"^\(\d{1,2}\)")
# words that only make sense next to the sentence before them ("No OTHER customer...")
CONTEXT_WORDS = {
    "other", "others", "another", "such", "same", "these", "those", "above", "below",
    "former", "latter", "foregoing", "aforementioned", "additional", "additionally",
}  # fmt: skip
_NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
# cross-references and boilerplate are not factual claims about the business
_REFERENCE = re.compile(
    r"\b(see|refer|herein|incorporated|pursuant|Item\s+\d|Part\s+[IV]+|Notes?\s+\d|Note\s+to)\b|[\"“”]",
    re.I,
)
# a claim worth checking talks about money or business performance
_ANCHORS = re.compile(
    r"\b(sales|revenues?|income|margin|expenses?|costs?|cash|earnings|profit|operating|"
    r"segment|dividends?|repurchase|debt|capital|tax|subscribers?|members?|stores?|"
    r"shares|assets|liabilities)\b",
    re.I,
)


@dataclass(frozen=True)
class Candidate:
    sentence: str
    chunk_id: str


@dataclass
class ProseClaim:
    id: str
    split: str
    ticker: str
    company: str
    fiscal_year: int
    accession: str
    text: str
    sentence: str
    label: str  # supported | contradicted | unsupported
    error_type: str | None = None
    source_chunk_id: str | None = None
    flipped: dict[str, str] | None = None
    donor: dict[str, str] | None = None
    extra: dict[str, str] = field(default_factory=dict)
    original_sentence: str | None = None  # set when `sentence` is a paraphrase
    cite: bool = True  # False: the claim does not name the filing or year it relies on


def clean(sentence: str) -> str:
    return sentence.lstrip("•·-–— ").strip()


def is_candidate(sentence: str) -> bool:
    words = sentence.split()
    if not (10 <= len(words) <= 45) or "|" in sentence or not sentence.endswith("."):
        return False
    if not re.search(r"\d", sentence) or _BAD_START.match(sentence):
        return False
    if _REFERENCE.search(sentence) or not _ANCHORS.search(sentence):
        return False
    if _FOOTNOTE.match(sentence):
        return False
    lowered = {w.lower() for w in _WORD.findall(sentence)}
    return not (lowered & MODALS) and not (lowered & CONTEXT_WORDS)


def norm_number(token: str) -> str:
    """'4.0', '4' and '4.00' are the same figure; '1,372' is '1372'."""
    value = Decimal(token.replace(",", "").rstrip("."))
    return format(value.normalize(), "f")


def number_tokens(text: str) -> set[str]:
    out: set[str] = set()
    for raw in _NUMBER.findall(text):
        try:
            out.add(norm_number(raw))
        except InvalidOperation:
            continue
    return out


def specific_numbers(sentence: str) -> set[str]:
    """Figures that pin a sentence to one company: not years, not small whole numbers."""
    out: set[str] = set()
    for raw in _NUMBER.findall(sentence):
        try:
            value = Decimal(raw.replace(",", "").rstrip("."))
        except InvalidOperation:
            continue
        if 1990 <= value <= 2040 and value == value.to_integral_value():
            continue  # a year
        if value >= 100 or value != value.to_integral_value():
            out.add(norm_number(raw))
    return out


def figure_appears_in(figure: str, filing_numbers: set[str]) -> bool:
    """Is this figure in the filing, allowing for a change of unit (millions vs billions)?"""
    value = Decimal(figure)
    variants = {figure, norm_number(str(value * 1000)), norm_number(str(value / 1000))}
    return bool(variants & filing_numbers)


def candidates(chunks: list[Chunk]) -> list[Candidate]:
    seen: set[str] = set()
    out: list[Candidate] = []
    for chunk in chunks:
        for raw in split_sentences(chunk.text):
            sentence = clean(raw)
            if is_candidate(sentence) and sentence not in seen:
                seen.add(sentence)
                out.append(Candidate(sentence, chunk.id))
    return out


def flip_direction(sentence: str) -> tuple[str, str, str] | None:
    """Flip the one direction word. Returns (new sentence, old word, new word) or None."""
    tokens = list(_WORD.finditer(sentence))
    hits = [m for m in tokens if m.group().lower() in DIRECTION_WORDS]
    if len(hits) != 1 or hits[0].group().lower() not in FLIPS:
        return None
    m = hits[0]
    old = m.group()
    new = FLIPS[old.lower()]
    if old[0].isupper():
        new = new.capitalize()
    return sentence[: m.start()] + new + sentence[m.end() :], old, new


def _jaccard(a: str, b: str) -> float:
    x = {w.lower() for w in _WORD.findall(a)}
    y = {w.lower() for w in _WORD.findall(b)}
    return len(x & y) / len(x | y) if x and y else 0.0


def claim_text(company: str, fiscal_year: int, sentence: str, cite: bool = True) -> str:
    """With a citation the claim names the report and year it relies on; without one it
    only names the company, and the checker must work out which filing to read."""
    if cite:
        return f"According to {company}'s annual report for fiscal {fiscal_year}: {sentence}"
    return f"{company}: {sentence}"


def _make_claim(
    split: str,
    ticker: str,
    company: str,
    year: int,
    accession: str,
    label: str,
    sentence: str,
    n: int,
    **extra: object,
) -> ProseClaim:
    return ProseClaim(
        id=f"{split}-{ticker}-{accession.replace('-', '')[-12:]}-{label[0]}{n:03d}",
        split=split,
        ticker=ticker,
        company=company,
        fiscal_year=year,
        accession=accession,
        text=claim_text(company, year, sentence),
        sentence=sentence,
        label=label,
        **extra,  # type: ignore[arg-type]
    )


def build_prose_claims(
    split: str,
    filings: dict[tuple[str, str], tuple[int, list[Chunk]]],
    names: dict[str, str],
    per_class: int,
    seed: int,
) -> list[ProseClaim]:
    """filings: (ticker, accession) -> (fiscal year, chunks)."""
    cands = {key: candidates(chunks) for key, (_, chunks) in filings.items()}
    filing_numbers = {
        key: number_tokens(" ".join(c.text for c in chunks)) for key, (_, chunks) in filings.items()
    }
    out: list[ProseClaim] = []
    for (ticker, accession), (year, _chunks) in sorted(filings.items()):
        rng = random.Random(f"prose:{seed}:{split}:{ticker}:{accession}")
        mine = list(cands[(ticker, accession)])
        rng.shuffle(mine)
        company = names[ticker]
        target_sentences = [c.sentence for c in mine]

        make = partial(_make_claim, split, ticker, company, year, accession)

        used: set[str] = set()
        n = 0
        for cand in mine:
            if n >= per_class:
                break
            out.append(make("supported", cand.sentence, n, source_chunk_id=cand.chunk_id))
            used.add(cand.sentence)
            n += 1
        n = 0
        for cand in mine:
            if n >= per_class:
                break
            flipped = flip_direction(cand.sentence) if cand.sentence not in used else None
            if flipped is None:
                continue
            sentence, old, new = flipped
            out.append(
                make(
                    "contradicted",
                    sentence,
                    n,
                    error_type="contradicted_by_source",
                    source_chunk_id=cand.chunk_id,
                    flipped={"from": old, "to": new},
                )
            )
            used.add(cand.sentence)
            n += 1
        donors = [
            (other, c) for (other, _acc), cs in sorted(cands.items()) if other != ticker for c in cs
        ]
        rng.shuffle(donors)
        n = 0
        for other, cand in donors:
            if n >= per_class:
                break
            if names[other].lower() in cand.sentence.lower() or other in cand.sentence:
                continue
            if any(_jaccard(cand.sentence, t) >= 0.5 for t in target_sentences):
                continue
            # Guarantee: the sentence has a company-specific figure that the target
            # filing never mentions (even rescaled), so the filing cannot support it.
            figures = specific_numbers(cand.sentence)
            if not figures or any(
                figure_appears_in(f, filing_numbers[(ticker, accession)]) for f in figures
            ):
                continue
            out.append(
                make(
                    "unsupported",
                    cand.sentence,
                    n,
                    error_type="misattribution",
                    donor={"ticker": other, "chunk_id": cand.chunk_id},
                )
            )
            n += 1
    return out


def validate_claims(claims: list[ProseClaim]) -> list[str]:
    problems: list[str] = []
    ids = [c.id for c in claims]
    if len(set(ids)) != len(ids):
        problems.append("duplicate claim ids")
    for c in claims:
        if c.text != claim_text(c.company, c.fiscal_year, c.sentence, c.cite):
            problems.append(f"{c.id}: text does not match its parts")
        if c.label == "contradicted" and not (
            c.flipped or c.extra.get("changed") or c.extra.get("parts")
        ):
            problems.append(f"{c.id}: contradicted without a recorded change")
        donor_class = c.extra.get("class") in (None, "other_company")
        if (
            c.label == "unsupported"
            and c.error_type == "misattribution"
            and donor_class
            and not c.donor
        ):
            problems.append(f"{c.id}: misattributed claim without a recorded donor")
        if (c.label == "supported") != (c.error_type is None):
            problems.append(f"{c.id}: error_type present iff not supported")
    return problems


def write_claims(claims: list[ProseClaim], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(asdict(c)) for c in claims) + "\n", encoding="utf-8")


def read_claims(path: Path) -> list[ProseClaim]:
    return [ProseClaim(**json.loads(line)) for line in path.read_text("utf-8").splitlines() if line]
