"""Turning 10-K filings into searchable text chunks.

A 10-K is a long HTML document. For checking prose claims we need its sentences,
grouped into passages a retriever can search, each tagged with where it came from
(company, filing, fiscal year, and which "Item" of the report).

Steps:
  1. strip the hidden XBRL header and scripts, turn block tags into line breaks
  2. track the current Item heading ("Item 7. Management's Discussion...")
  3. cut paragraphs into chunks of at most ~120 words, on sentence boundaries
Tables stay in the text (as lines) but are filtered out of claim candidates later.
"""

from __future__ import annotations

import html
import json
import re
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

_HEADER = re.compile(r"<ix:header>.*?</ix:header>", re.S | re.I)
_DROP = re.compile(r"<(script|style)\b.*?</\1>", re.S | re.I)
_BLOCK = re.compile(r"</?(?:p|div|br|tr|li|h[1-6]|table|section|ul|ol)\b[^>]*>", re.I)
_CELL = re.compile(r"</?(?:td|th)\b[^>]*>", re.I)
_TAGS = re.compile(r"<[^>]+>")
_ITEM = re.compile(r"^\s*item\s+(\d{1,2}[a-c]?)\s*[.:—-]", re.I)
# Some companies file a designed annual report whose body has section titles only, with
# the Item numbers in a cross-reference list at the end.
_TITLES = (
    (re.compile(r"management.s discussion and analysis( of .{0,80})?", re.I), "7"),
    (re.compile(r"risk factors", re.I), "1A"),
    (re.compile(r"consolidated statements? of (income|operations|earnings)", re.I), "8"),
)
_SENT_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"“(])")
_ABBREV = ("U.S", "Inc", "Corp", "Co", "Ltd", "No", "vs", "e.g", "i.e", "approx")

MAX_WORDS = 120


@dataclass(frozen=True)
class Chunk:
    id: str
    ticker: str
    accession: str
    fiscal_year: int
    item: str  # "7" for MD&A, "1A" for risk factors, ... or "" if unknown
    text: str


def html_to_lines(doc: str) -> list[str]:
    doc = _HEADER.sub(" ", doc)
    doc = _DROP.sub(" ", doc)
    doc = _BLOCK.sub("\n", doc)
    doc = _CELL.sub(" | ", doc)
    text = html.unescape(_TAGS.sub(" ", doc)).replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", line).strip(" |") for line in text.splitlines()]
    return [line for line in lines if line]


def split_sentences(text: str) -> list[str]:
    """Split on sentence ends, without cutting after common abbreviations."""
    parts = _SENT_END.split(text)
    merged: list[str] = []
    for part in parts:
        if merged and merged[-1].rstrip(".").endswith(_ABBREV):
            merged[-1] = f"{merged[-1]} {part}"
        else:
            merged.append(part)
    return [p.strip() for p in merged if p.strip()]


def _numbered_heading(line: str) -> str | None:
    match = _ITEM.match(line)
    return match.group(1).upper() if match and len(line) < 140 else None


def _titled_heading(line: str) -> str | None:
    return next((item for title, item in _TITLES if title.fullmatch(line.strip())), None)


def build_chunks(doc: str, ticker: str, accession: str, fiscal_year: int) -> list[Chunk]:
    lines = html_to_lines(doc)
    chunks = _cut(lines, _numbered_heading, ticker, accession, fiscal_year)
    if any(c.item == "7" for c in chunks):
        return chunks
    return _cut(lines, _titled_heading, ticker, accession, fiscal_year)


def _cut(
    lines: list[str],
    heading_of: Callable[[str], str | None],
    ticker: str,
    accession: str,
    fiscal_year: int,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    item = ""
    for line in lines:
        heading = heading_of(line)
        if heading is not None:
            item = heading
            continue
        if len(line.split()) < 12 or line.count("|") >= 2:
            continue  # headings, page numbers, and table rows (several cells on one line)
        current: list[str] = []
        words = 0
        for sentence in split_sentences(line):
            n = len(sentence.split())
            if current and words + n > MAX_WORDS:
                chunks.append(_chunk(chunks, ticker, accession, fiscal_year, item, current))
                current, words = [], 0
            current.append(sentence)
            words += n
        if current:
            chunks.append(_chunk(chunks, ticker, accession, fiscal_year, item, current))
    return chunks


def _chunk(
    chunks: list[Chunk],
    ticker: str,
    accession: str,
    fiscal_year: int,
    item: str,
    sentences: list[str],
) -> Chunk:
    return Chunk(
        id=f"{ticker}-{accession}-{len(chunks):05d}",
        ticker=ticker,
        accession=accession,
        fiscal_year=fiscal_year,
        item=item,
        text=" ".join(sentences),
    )


def write_chunks(chunks: list[Chunk], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(asdict(c)) for c in chunks) + "\n", encoding="utf-8")


def read_chunks(path: Path) -> list[Chunk]:
    return [Chunk(**json.loads(line)) for line in path.read_text("utf-8").splitlines() if line]
