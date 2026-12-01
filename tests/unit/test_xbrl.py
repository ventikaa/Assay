from decimal import Decimal

from assay.evidence.xbrl import FactStore, is_annual_length

COMPANYFACTS = {
    "facts": {
        "us-gaap": {
            "Revenues": {
                "units": {
                    "USD": [
                        {
                            "start": "2024-09-29",
                            "end": "2025-09-27",
                            "val": 416161000000,
                            "accn": "0000320193-25-000079",
                            "fy": 2025,
                            "fp": "FY",
                            "form": "10-K",
                            "filed": "2025-10-31",
                            "frame": "CY2025",
                        },
                        {  # the same year, repeated as a comparison column in the next filing
                            "start": "2024-09-29",
                            "end": "2025-09-27",
                            "val": 416161000000,
                            "accn": "0000320193-26-000010",
                            "fy": 2026,
                            "fp": "Q1",
                            "form": "10-Q",
                            "filed": "2026-01-30",
                        },
                        {  # a quarter, not a year
                            "start": "2025-06-29",
                            "end": "2025-09-27",
                            "val": 102466000000,
                            "form": "10-K",
                            "filed": "2025-10-31",
                        },
                    ]
                }
            },
            "Assets": {
                "units": {
                    "USD": [
                        {
                            "end": "2025-09-27",
                            "val": 359241000000,
                            "form": "10-K",
                            "filed": "2025-10-31",
                        }
                    ]
                }
            },
            "EarningsPerShareBasic": {
                "units": {"USD/shares": [{"start": "2024-09-29", "end": "2025-09-27", "val": 7.49}]}
            },
        },
        "ifrs-full": {"Revenue": {"units": {"EUR": [{"end": "2024-12-31", "val": 1}]}}},
        "dei": {
            "EntityCommonStockSharesOutstanding": {
                "units": {"shares": [{"end": "2025-10-17", "val": 14776353000}]}
            }
        },
    }
}


def loaded_store() -> FactStore:
    store = FactStore()
    store.ingest_companyfacts("320193", COMPANYFACTS)
    return store


def test_ingest_counts_rows_and_skips_unsupported_taxonomies() -> None:
    store = FactStore()
    # 3 revenue + 1 assets + 1 EPS (us-gaap) + 1 dei = 6; ifrs-full is ignored
    assert store.ingest_companyfacts("320193", COMPANYFACTS) == 6
    assert store.count() == 6


def test_lookup_returns_exact_decimals() -> None:
    facts = loaded_store().lookup("320193", "EarningsPerShareBasic", "USD/shares")
    assert facts[0].val == Decimal("7.49")
    assert isinstance(facts[0].val, Decimal)


def test_cik_is_normalised_so_padding_does_not_matter() -> None:
    store = loaded_store()
    assert len(store.lookup("0000320193", "Assets")) == 1
    assert len(store.lookup("320193", "Assets")) == 1


def test_duration_and_instant_facts_are_told_apart() -> None:
    store = loaded_store()
    assets = store.lookup("320193", "Assets")[0]
    revenue = store.lookup("320193", "Revenues")[0]
    assert not assets.is_duration
    assert assets.duration_days is None
    assert revenue.is_duration
    assert revenue.duration_days == 363  # a 52-week year, one day short of 364


def test_same_fact_in_several_filings_is_kept_with_its_source() -> None:
    revenue = [f for f in loaded_store().lookup("320193", "Revenues") if f.end == "2025-09-27"]
    forms = sorted((f.form or "", f.accn or "") for f in revenue if f.start == "2024-09-29")
    assert [form for form, _ in forms] == ["10-K", "10-Q"]


def test_reingest_replaces_instead_of_duplicating() -> None:
    store = loaded_store()
    store.ingest_companyfacts("320193", COMPANYFACTS)
    assert store.count("320193") == 6


def test_annual_coverage_ignores_quarters() -> None:
    coverage = loaded_store().annual_concept_coverage("320193", ["Revenues", "Missing"])
    assert coverage == {"Revenues": 1, "Missing": 0}


def test_annual_length_allows_52_and_53_week_years() -> None:
    assert is_annual_length(364)
    assert is_annual_length(371)
    assert is_annual_length(365)
    assert not is_annual_length(91)
    assert not is_annual_length(None)
