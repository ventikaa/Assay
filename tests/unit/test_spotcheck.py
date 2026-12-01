from assay.bench.spotcheck import filing_url, render_sheet, sample_outputs


def record(i: int, bad: bool) -> dict[str, object]:
    return {
        "id": f"dev-X-{i}",
        "has_error": bad,
        "text": "Apple reported revenue of $416.2 billion in fiscal 2025.",
        "claims": [
            {
                "id": f"dev-X-{i}-c0",
                "metric": "revenue",
                "company": "Apple",
                "ticker": "AAPL",
                "stated_year": 2025,
                "sentence": "Apple reported revenue of $416.2 billion in fiscal 2025.",
                "text_value": "$416.2 billion",
                "stated_value": "416200000000",
                "rounding_unit": "100000000",
                "true_value": "416161000000",
                "label": "incorrect" if bad else "correct",
                "error_type": "temporal_error" if bad else None,
                "operator": "period_shift" if bad else None,
                "value_source": "fiscal 2024" if bad else None,
                "evidence": {
                    "concept": "Revenues",
                    "accession": "0000320193-25-000079",
                    "period_end": "2025-09-27",
                },
            }
        ],
    }


def test_filing_url_has_no_dashes_and_no_leading_zeros() -> None:
    assert (
        filing_url("0000320193", "0000320193-25-000079")
        == "https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/"
    )


def test_sample_takes_requested_mix_and_is_repeatable() -> None:
    records = [record(i, i % 2 == 0) for i in range(20)]
    a = sample_outputs(records, 3, 2, seed=5)
    b = sample_outputs(records, 3, 2, seed=5)  # type: ignore[arg-type]
    assert [r["id"] for r in a] == [r["id"] for r in b]
    assert sum(1 for r in a if r["has_error"]) == 3
    assert len(a) == 5


def test_sheet_shows_label_filing_and_checkboxes() -> None:
    sheet = render_sheet([record(1, True)], {"AAPL": "0000320193"}, "T")  # type: ignore[list-item]
    assert "temporal_error via period_shift" in sheet
    assert "number really from: fiscal 2024" in sheet
    assert "/edgar/data/320193/" in sheet
    assert "- [ ] true value matches the filing" in sheet
