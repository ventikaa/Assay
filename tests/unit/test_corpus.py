from assay.corpus.filings import build_chunks, html_to_lines, split_sentences

DOC = """
<html><body>
<ix:header><ix:hidden>HIDDEN XBRL STUFF should never appear</ix:hidden></ix:header>
<p>Item 7. Management's Discussion and Analysis</p>
<p>Net sales increased 6% during 2025 compared to 2024, primarily due to higher net sales of
Services and iPhone. Gross margin was 46.9%, driven by a favorable product mix.</p>
<table><tr><td>Latin America</td><td>5,357,521</td><td>4,839,816</td>
<td>11</td><td>%</td></tr></table>
<p>Item 1A. Risk Factors</p>
<p>The Company is exposed to risks from changes in the U.S. dollar relative to other currencies
and these changes could materially affect its reported results of operations in future periods.</p>
</body></html>
"""


def test_hidden_xbrl_header_and_table_rows_are_dropped() -> None:
    chunks = build_chunks(DOC, "AAPL", "0001", 2025)
    text = " ".join(c.text for c in chunks)
    assert "HIDDEN" not in text
    assert "5,357,521" not in text
    assert "Net sales increased 6%" in text


def test_chunks_carry_the_item_they_came_from() -> None:
    chunks = build_chunks(DOC, "AAPL", "0001", 2025)
    by_item = {c.item for c in chunks}
    assert by_item == {"7", "1A"}
    assert all(c.ticker == "AAPL" and c.fiscal_year == 2025 for c in chunks)
    assert chunks[0].id.startswith("AAPL-0001-")


def test_sentences_are_not_split_after_abbreviations() -> None:
    parts = split_sentences("The U.S. dollar rose. Sales fell at Acme Corp. in Europe. Costs held.")
    assert parts[0] == "The U.S. dollar rose."
    assert any(p.startswith("Sales fell at Acme Corp. in Europe") for p in parts)


def test_html_to_lines_makes_one_line_per_block() -> None:
    assert html_to_lines("<p>one</p><p>two</p>") == ["one", "two"]
