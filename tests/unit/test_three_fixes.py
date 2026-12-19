import json
from typing import Any

from assay.bench.factbook import naming_offset
from assay.corpus.filings import build_chunks
from assay.evidence.xbrl import FactStore
from assay.extract.extractor import MAX_TOKENS, LLMExtractor
from assay.llm import Budget, DiskCache, LLMClient, LLMRequest, Pricing
from assay.llm.backends import FakeBackend

CIK = "0000000001"


def store_with(*filings: tuple[str, str, str, int]) -> FactStore:
    """(accession, start, end, fy the filing claims)"""
    store = FactStore()
    entries = [
        {"start": s, "end": e, "val": 5, "accn": a, "fy": fy, "fp": "FY", "form": "10-K"}
        for a, s, e, fy in filings
    ]
    facts: dict[str, Any] = {"us-gaap": {"Revenues": {"units": {"USD": entries}}}}
    store.ingest_companyfacts(CIK, {"facts": facts})
    return store


def test_year_naming_follows_the_company() -> None:
    store = store_with(
        ("a", "2023-01-30", "2024-01-28", 2023), ("b", "2024-01-29", "2025-02-02", 2024)
    )
    assert naming_offset(store, CIK) == -1


def test_one_mistagged_filing_changes_nothing() -> None:
    store = store_with(
        ("a", "2022-07-01", "2023-06-30", 2023),
        ("b", "2023-07-01", "2024-06-30", 2024),
        ("c", "2024-07-01", "2025-06-30", 2024),
    )
    assert naming_offset(store, CIK) == 0


SENTENCE = "Sales rose across every region because demand for our products stayed strong all year."


def test_section_titles_are_used_when_there_are_no_item_headings() -> None:
    doc = f"<p>Management's Discussion and Analysis</p><p>{SENTENCE}</p><p>Risk Factors</p>"
    chunks = build_chunks(doc + f"<p>{SENTENCE}</p>", "X", "acc", 2025)
    assert [c.item for c in chunks] == ["7", "1A"]


def test_numbered_headings_still_win() -> None:
    doc = f"<p>Item 7. Discussion</p><p>{SENTENCE}</p><p>Risk Factors</p><p>{SENTENCE}</p>"
    assert [c.item for c in build_chunks(doc, "X", "acc", 2025)] == ["7", "7"]


def test_a_cut_off_reply_is_retried_with_more_room(tmp_path: Any) -> None:
    limits: list[int] = []

    def answer(request: LLMRequest) -> str:
        limits.append(request.max_tokens)
        return '{"claims": [' if len(limits) == 1 else json.dumps({"claims": []})

    client = LLMClient(
        FakeBackend(answer),
        DiskCache(tmp_path),
        Budget(max_cost_usd=1.0, pricing=Pricing(1.0, 1.0)),
    )
    assert LLMExtractor(client, "m").extract("o", "Text.").issues == []
    assert limits == list(MAX_TOKENS)
