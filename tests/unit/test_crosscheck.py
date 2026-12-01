from decimal import Decimal
from pathlib import Path

import httpx

from assay.bench.crosscheck import check_claim, parse_contexts, parse_ixbrl
from assay.evidence import SecClient

DOC = """
<html><body>
<ix:header><ix:resources>
<xbrli:context id="FY25"><xbrli:entity></xbrli:entity><xbrli:period>
  <xbrli:startDate>2024-09-29</xbrli:startDate><xbrli:endDate>2025-09-27</xbrli:endDate>
</xbrli:period></xbrli:context>
<xbrli:context id="FY25seg"><xbrli:entity><xbrli:segment>
  <xbrldi:explicitMember dimension="x">y</xbrldi:explicitMember></xbrli:segment></xbrli:entity>
  <xbrli:period><xbrli:startDate>2024-09-29</xbrli:startDate>
  <xbrli:endDate>2025-09-27</xbrli:endDate></xbrli:period></xbrli:context>
<xbrli:context id="BS25"><xbrli:entity></xbrli:entity><xbrli:period>
  <xbrli:instant>2025-09-27</xbrli:instant></xbrli:period></xbrli:context>
</ix:resources></ix:header>
<table>
<tr><td>Total net sales</td><td>$ <ix:nonFraction name="us-gaap:Revenues" contextRef="FY25"
  unitRef="usd" scale="6" decimals="-6">416,161</ix:nonFraction></td></tr>
<tr><td>iPhone</td><td><ix:nonFraction name="us-gaap:Revenues" contextRef="FY25seg"
  scale="6">209,586</ix:nonFraction></td></tr>
<tr><td>Net loss</td><td>(<ix:nonFraction name="us-gaap:NetIncomeLoss" contextRef="FY25" scale="6"
  sign="-">1,200</ix:nonFraction>)</td></tr>
<tr><td>Total assets</td><td><ix:nonFraction name="us-gaap:Assets" contextRef="BS25"
  scale="6">359,241</ix:nonFraction></td></tr>
<tr><td>EPS</td><td><ix:nonFraction name="us-gaap:EarningsPerShareDiluted" contextRef="FY25"
  scale="0">7.46</ix:nonFraction></td></tr>
<tr><td>Dash</td><td><ix:nonFraction name="us-gaap:Other"
  contextRef="FY25">—</ix:nonFraction></td></tr>
</table></body></html>
"""


def test_contexts_capture_periods_and_dimensions() -> None:
    contexts = parse_contexts(DOC)
    assert contexts["FY25"].start == "2024-09-29" and not contexts["FY25"].has_dimensions
    assert contexts["FY25seg"].has_dimensions
    assert contexts["BS25"].start is None and contexts["BS25"].end == "2025-09-27"


def test_scaled_values_and_signs_are_read_exactly() -> None:
    by_name = {(f.concept, f.context.has_dimensions): f for f in parse_ixbrl(DOC)}
    assert by_name[("Revenues", False)].value == Decimal("416161000000")
    assert by_name[("NetIncomeLoss", False)].value == Decimal("-1200000000")
    assert by_name[("EarningsPerShareDiluted", False)].value == Decimal("7.46")
    assert "Total net sales" in by_name[("Revenues", False)].row_text
    assert not any(f.concept == "Other" for f in parse_ixbrl(DOC))  # a dash is not a number


def test_matching_value_found_and_segment_figures_ignored() -> None:
    facts = parse_ixbrl(DOC)
    ok = check_claim(
        facts, "Revenues", "2024-09-29", "2025-09-27", Decimal("416161000000"), "revenue"
    )
    assert ok.status == "match"
    assert ok.label_plausible  # the row says "Total net sales"
    wrong = check_claim(
        facts, "Revenues", "2024-09-29", "2025-09-27", Decimal("209586000000"), "revenue"
    )
    assert wrong.status == "mismatch"  # the segment figure must not count


def test_instant_facts_use_no_start_date() -> None:
    facts = parse_ixbrl(DOC)
    r = check_claim(facts, "Assets", None, "2025-09-27", Decimal("359241000000"), "total_assets")
    assert r.status == "match"


def test_absent_fact_is_reported_not_guessed() -> None:
    r = check_claim(parse_ixbrl(DOC), "Revenues", "2023-10-01", "2024-09-28", Decimal(1), "revenue")
    assert r.status == "not_in_document"


def test_implausible_row_label_is_surfaced() -> None:
    facts = parse_ixbrl(DOC)
    r = check_claim(facts, "Assets", None, "2025-09-27", Decimal("359241000000"), "net_income")
    assert r.status == "match" and not r.label_plausible


def test_text_documents_are_cached_like_json(tmp_path: Path) -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        return httpx.Response(200, text="<html>hello</html>")

    http = httpx.Client(transport=httpx.MockTransport(handler))
    client = SecClient("Test test@example.com", tmp_path, http_client=http, sleep=lambda s: None)
    assert client.get_text("https://www.sec.gov/a.htm") == "<html>hello</html>"
    assert client.get_text("https://www.sec.gov/a.htm") == "<html>hello</html>"
    assert len(calls) == 1
