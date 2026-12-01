from pathlib import Path
from typing import Any

import httpx
import pytest

from assay.evidence import SecClient, cik10, profile_company, resolve_ticker

TICKERS = {
    "0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."},
    "1": {"cik_str": 1065280, "ticker": "NFLX", "title": "NETFLIX INC"},
}

SUBMISSIONS = {
    "name": "Apple Inc.",
    "fiscalYearEnd": "0927",
    "filings": {
        "recent": {
            "form": ["8-K", "10-K", "10-Q", "10-K", "20-F"],
            "reportDate": ["", "2025-09-27", "2025-06-28", "2024-09-28", "2023-12-31"],
            "filingDate": ["2025-11-01", "2025-10-31", "2025-08-01", "2024-11-01", "2024-03-01"],
            "accessionNumber": ["a1", "a2", "a3", "a4", "a5"],
            "primaryDocument": ["x.htm", "aapl-10k.htm", "q.htm", "aapl-10k-24.htm", "f.htm"],
        }
    },
}


def make_client(tmp_path: Path, handler: Any, **kwargs: Any) -> SecClient:
    http = httpx.Client(transport=httpx.MockTransport(handler))
    return SecClient("Test Person test@example.com", tmp_path, http_client=http, **kwargs)


def test_cik_is_padded_to_ten_digits() -> None:
    assert cik10(320193) == "0000320193"
    assert cik10("0000320193") == "0000320193"


def test_ticker_resolution_is_case_insensitive() -> None:
    assert resolve_ticker(TICKERS, "aapl") == ("0000320193", "Apple Inc.")


def test_unknown_ticker_raises() -> None:
    with pytest.raises(KeyError):
        resolve_ticker(TICKERS, "ZZZZ")


def test_missing_contact_string_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        SecClient("  ", tmp_path)


def test_sends_user_agent_and_caches(tmp_path: Path) -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.headers["user-agent"])
        return httpx.Response(200, json={"ok": True})

    client = make_client(tmp_path, handler, sleep=lambda s: None)
    client.get_json("https://data.sec.gov/x.json")
    client.get_json("https://data.sec.gov/x.json")  # served from disk
    assert seen == ["Test Person test@example.com"]
    assert client.requests_made == 1


def test_requests_are_spaced_out(tmp_path: Path) -> None:
    sleeps: list[float] = []
    now = [100.0]

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"u": str(request.url)})

    client = make_client(
        tmp_path,
        handler,
        min_interval_s=0.2,
        sleep=lambda s: sleeps.append(s),
        clock=lambda: now[0],
    )
    client.get_json("https://data.sec.gov/a.json")
    now[0] += 0.05  # only 50 ms later
    client.get_json("https://data.sec.gov/b.json")
    assert len(sleeps) == 1
    assert sleeps[0] == pytest.approx(0.15)


def test_http_errors_raise(tmp_path: Path) -> None:
    client = make_client(tmp_path, lambda request: httpx.Response(403), sleep=lambda s: None)
    with pytest.raises(httpx.HTTPStatusError):
        client.get_json("https://data.sec.gov/x.json")


def test_profile_counts_annual_forms_and_skips_others(tmp_path: Path) -> None:
    client = make_client(
        tmp_path, lambda request: httpx.Response(200, json=SUBMISSIONS), sleep=lambda s: None
    )
    profile = profile_company(client, TICKERS, "AAPL")
    assert profile.cik == "0000320193"
    assert profile.fiscal_year_end == "0927"
    assert profile.annual_forms == {"10-K": 2, "20-F": 1}
    assert [f.accession for f in profile.recent_annual_filings] == ["a2", "a4", "a5"]


def test_cik_override_replaces_the_ticker_file_identity(tmp_path: Path) -> None:
    urls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        urls.append(str(request.url))
        return httpx.Response(200, json=SUBMISSIONS)

    client = make_client(tmp_path, handler, sleep=lambda s: None)
    profile = profile_company(client, TICKERS, "AAPL", cik_override="34088")
    assert profile.cik == "0000034088"
    assert urls == ["https://data.sec.gov/submissions/CIK0000034088.json"]
