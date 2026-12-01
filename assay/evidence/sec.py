"""Polite, cached access to SEC EDGAR.

The SEC asks every automated client to (1) identify itself in a `User-Agent`
header and (2) stay under 10 requests per second. This client does both, and
saves every response on disk, so each URL is downloaded at most once.

Public data only. The contact string comes from the SEC_USER_AGENT variable in
your git-ignored `.env`; it is sent to the SEC and is never written to the cache.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import httpx

from assay.config import load_dotenv
from assay.llm.cache import DiskCache, cache_key

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik10}.json"
ANNUAL_FORMS = ("10-K", "10-K405", "20-F", "40-F")


def cik10(cik: int | str) -> str:
    """SEC identifiers are padded to 10 digits in URLs: 320193 -> '0000320193'."""
    return str(int(cik)).zfill(10)


class SecClient:
    def __init__(
        self,
        user_agent: str,
        cache_dir: str | Path = "data/raw/sec",
        min_interval_s: float = 0.2,
        http_client: httpx.Client | None = None,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if not user_agent.strip():
            raise ValueError("a contact string is required for SEC requests (SEC_USER_AGENT)")
        self._ua = user_agent
        self._cache = DiskCache(cache_dir)
        self._min_interval = min_interval_s
        self._http = http_client or httpx.Client(timeout=30.0)
        self._sleep = sleep
        self._clock = clock
        self._last_request = float("-inf")
        self.requests_made = 0

    @classmethod
    def from_env(cls, **kwargs: Any) -> SecClient:
        load_dotenv()
        return cls(os.environ.get("SEC_USER_AGENT", ""), **kwargs)

    def _fetch(self, url: str) -> httpx.Response:
        wait = self._min_interval - (self._clock() - self._last_request)
        if wait > 0:
            self._sleep(wait)
        response = self._http.get(url, headers={"User-Agent": self._ua})
        self._last_request = self._clock()
        self.requests_made += 1
        response.raise_for_status()
        return response

    def get_json(self, url: str) -> dict[str, Any]:
        key = cache_key({"url": url})
        hit = self._cache.get(key)
        if hit is not None:
            return hit
        data = self._fetch(url).json()
        if not isinstance(data, dict):
            raise RuntimeError(f"unexpected response shape from {url}")
        self._cache.put(key, data)
        return data

    def get_text(self, url: str) -> str:
        """A document (for example a filing's HTML), cached on disk like JSON responses."""
        key = cache_key({"url": url, "kind": "text"})
        hit = self._cache.get(key)
        if hit is not None:
            return str(hit["text"])
        text = self._fetch(url).text
        self._cache.put(key, {"text": text})
        return text


@dataclass(frozen=True)
class AnnualFiling:
    form: str
    report_date: str  # end of the fiscal period, e.g. 2025-09-27
    filing_date: str
    accession: str
    primary_document: str


@dataclass(frozen=True)
class CompanyProfile:
    ticker: str
    cik: str
    name: str
    fiscal_year_end: str  # MMDD, as the SEC reports it
    annual_forms: dict[str, int]  # how many of each annual form type were found
    recent_annual_filings: tuple[AnnualFiling, ...]


def resolve_ticker(tickers: dict[str, Any], ticker: str) -> tuple[str, str]:
    """Look a ticker up in the SEC's own ticker file. Returns (cik10, official name)."""
    wanted = ticker.upper()
    for entry in tickers.values():
        if str(entry.get("ticker", "")).upper() == wanted:
            return cik10(entry["cik_str"]), str(entry.get("title", ""))
    raise KeyError(f"ticker not found in the SEC ticker file: {ticker}")


def profile_company(
    client: SecClient,
    tickers: dict[str, Any],
    ticker: str,
    cik_override: str | None = None,
) -> CompanyProfile:
    """Build a company profile from the SEC's submissions record.

    `cik_override` handles companies whose ticker now points at a new legal entity
    (for example after a holding-company reorganisation) while the filing history
    stays under the old identifier.
    """
    cik, listed_name = resolve_ticker(tickers, ticker)
    if cik_override is not None:
        cik = cik10(cik_override)
    data = client.get_json(SUBMISSIONS_URL.format(cik10=cik))
    recent = data.get("filings", {}).get("recent", {})
    forms: list[str] = recent.get("form", [])
    counts: dict[str, int] = {}
    annual: list[AnnualFiling] = []
    for i, form in enumerate(forms):
        if form not in ANNUAL_FORMS:
            continue
        counts[form] = counts.get(form, 0) + 1
        if len(annual) < 5:
            annual.append(
                AnnualFiling(
                    form=form,
                    report_date=str(recent["reportDate"][i]),
                    filing_date=str(recent["filingDate"][i]),
                    accession=str(recent["accessionNumber"][i]),
                    primary_document=str(recent["primaryDocument"][i]),
                )
            )
    return CompanyProfile(
        ticker=ticker.upper(),
        cik=cik,
        name=str(data.get("name") or listed_name),
        fiscal_year_end=str(data.get("fiscalYearEnd", "")),
        annual_forms=counts,
        recent_annual_filings=tuple(annual),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resolve benchmark companies on SEC EDGAR")
    parser.add_argument("--tickers", nargs="+", required=True)
    parser.add_argument("--out", type=Path, default=Path("bench/companies.json"))
    parser.add_argument(
        "--override",
        nargs="*",
        default=[],
        metavar="TICKER=CIK",
        help="use this CIK instead of the one the ticker file gives",
    )
    args = parser.parse_args(argv)
    overrides = dict(item.split("=", 1) for item in args.override)

    client = SecClient.from_env()
    tickers = client.get_json(TICKERS_URL)
    profiles = []
    for ticker in args.tickers:
        try:
            profile = profile_company(client, tickers, ticker, overrides.get(ticker.upper()))
        except KeyError as exc:
            print(f"{ticker}: NOT FOUND ({exc})")
            continue
        profiles.append(profile)
        forms = ", ".join(f"{k}x{v}" for k, v in sorted(profile.annual_forms.items())) or "none"
        print(
            f"{profile.ticker:5s} {profile.cik} FYE={profile.fiscal_year_end or '?':5s} "
            f"{forms:14s} {profile.name}"
        )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps([asdict(p) for p in profiles], indent=2), encoding="utf-8")
    print(f"\nsaved {args.out} ({client.requests_made} SEC requests)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
