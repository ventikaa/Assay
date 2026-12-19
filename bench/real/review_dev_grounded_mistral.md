# Review sheet: real model-written notes about dev companies

A model wrote each note from filing excerpts it was handed. For each line below, tick the box if
OUR VERDICT IS RIGHT, leave it empty if it is wrong, and add a few words if unsure.
Numbers: our verdict compares the figure with the value filed with the SEC (shown).
Prose: judge whether the sentence is backed by the filing text shown (only a short
excerpt is shown, so use the filing link if the excerpt is not enough).

## Part 1: dollar figures

- [ ] **PG fiscal 2026**: "Foreign exchange impacts bolstered net earnings by $224 million, while the dissolution of the Glad joint venture added a $261 million after-tax gain."
  - amount in the note: $261 million | metric: net_income | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number) and flagged as inconsistent with another figure in the note
  - why: stated 261000000 but filed value is 16046000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **WMT fiscal 2026**: "For fiscal 2026, Walmart reported a significant increase in net cash provided by operating activities, rising by $5.1 billion to $22.3 billion, driven by higher operating income, reduced cash tax paym"
  - amount in the note: $22.3 billion | metric: operating_cash_flow | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 22300000000.0 but filed value is 41565000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **XOM fiscal 2024**: "Capital expenditures totaled $21.9 billion, up $3.5 billion from 2022, with proceeds from asset sales and investments totaling $4.1 billion."
  - amount in the note: $21.9 billion | metric: capex | period: fiscal 2024
  - our verdict: **contradicted** (temporal_error)
  - why: stated 21900000000.0 but filed value is 24306000000; matches fiscal 2023
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **WMT fiscal 2026**: "Consolidated net income reached $22.3 billion, up $2.1 billion, with diluted EPS rising to $2.73, reflecting strength in eCommerce, grocery, and general merchandise sales, despite a $2.8 billion curre"
  - amount in the note: $22.3 billion | metric: net_income | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 22300000000.0 but filed value is 21893000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **WMT fiscal 2025**: "Free cash flow declined due to a $3.2 billion rise in capital expenditures, despite stronger operating cash flow."
  - amount in the note: $3.2 billion | metric: capex | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 3200000000.0 but filed value is 23783000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **NFLX fiscal 2024**: "Netflix's fiscal 2024 saw a 2% decline in streaming revenues to $33.7 billion, primarily offset by $124 million in hedging gains included in streaming revenues—a figure absent in prior years."
  - amount in the note: $33.7 billion | metric: revenue | period: fiscal 2024
  - our verdict: **contradicted** (temporal_error)
  - why: stated 33700000000.0 but filed value is 39000966000; matches fiscal 2023
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

- [ ] **AAPL fiscal 2026**: "Shareholder returns were aggressive, with $85.8 billion in buybacks and $15.7 billion in dividends ($0.27 per share), augmented by a new $100 billion repurchase program."
  - amount in the note: $0.27 per share | metric: eps_diluted | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 0.27 but filed value is 8.98; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=10-K

- [ ] **PG fiscal 2026**: "The Baby, Feminine & Family Care segment saw net sales rise 1% to $20.4 billion, driven by a 2% foreign exchange tailwind, though unit volumes declined 1% and organic sales (excluding FX and acquisiti"
  - amount in the note: $20.4 billion | metric: revenue | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 20400000000.0 but filed value is 87032000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **PG fiscal 2025**: "Fabric & Home Care net sales held steady at $29.6 billion, with organic growth of 2% and a 0.1-point market share gain."
  - amount in the note: $29.6 billion | metric: revenue | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number) and flagged as inconsistent with another figure in the note
  - why: stated 29600000000.0 but filed value is 84284000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **NFLX fiscal 2025**: "Cash and short-term investments declined by $518 million, driven by stock repurchases and debt repayments—$1,833 million in debt was repaid, yet foreign exchange losses of $72 million (primarily from "
  - amount in the note: $518 million | metric: cash | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 518000000 but filed value is 9033681000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

- [ ] **PG fiscal 2025**: "Fabric & Home Care maintained $29.6 billion in net sales, while Beauty declined 2% to $15.0 billion due to weaker SK-II performance and volume declines."
  - amount in the note: $15.0 billion | metric: revenue | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number) and flagged as inconsistent with another figure in the note
  - why: stated 15000000000.0 but filed value is 84284000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **PG fiscal 2025**: "Fabric & Home Care maintained $29.6 billion in net sales, while Beauty declined 2% to $15.0 billion due to weaker SK-II performance and volume declines."
  - amount in the note: $29.6 billion | metric: revenue | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number) and flagged as inconsistent with another figure in the note
  - why: stated 29600000000.0 but filed value is 84284000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **PG fiscal 2025**: "Earnings grew 7% to $16.0 billion, despite a 140 bps decline in net earnings margin to $2.7 billion, attributed to lower gross margins (driven by unfavorable product mix and higher commodities) and in"
  - amount in the note: $16.0 billion | metric: net_income | period: fiscal 2025
  - our verdict: **supported**
  - why: stated 16000000000.0 matches filed 15974000000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **PG fiscal 2025**: "Net sales rose 0.3% to $84.3 billion, with organic sales up 2%, driven by low single-digit growth across all segments except Beauty, which declined low single digits."
  - amount in the note: $84.3 billion | metric: revenue | period: fiscal 2025
  - our verdict: **supported** and flagged as inconsistent with another figure in the note
  - why: stated 84300000000.0 matches filed 84284000000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **PG fiscal 2025**: "Adjusted free cash flow fell 14% to $14.6 billion, while capital expenditures totaled $3.8 billion."
  - amount in the note: $3.8 billion | metric: capex | period: fiscal 2025
  - our verdict: **supported**
  - why: stated 3800000000.0 matches filed 3773000000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **WMT fiscal 2026**: "Consolidated net income reached $22.3 billion, up $2.1 billion, with diluted EPS rising to $2.73, reflecting strength in eCommerce, grocery, and general merchandise sales, despite a $2.8 billion curre"
  - amount in the note: $2.73 | metric: eps_diluted | period: fiscal 2026
  - our verdict: **supported**
  - why: stated 2.73 matches filed 2.73
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **WMT fiscal 2025**: "Walmart reported fiscal 2025 consolidated net income of $20.2 billion, up $3.9 billion year-over-year, with diluted EPS rising to $2.41 from $1.91 in fiscal 2024."
  - amount in the note: $2.41 | metric: eps_diluted | period: fiscal 2025
  - our verdict: **supported**
  - why: stated 2.41 matches filed 2.41
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **AAPL fiscal 2026**: "Shareholder returns were aggressive, with $85.8 billion in buybacks and $15.7 billion in dividends ($0.27 per share), augmented by a new $100 billion repurchase program."
  - amount in the note: $15.7 billion | metric: None | period: fiscal 2026
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=10-K

- [ ] **XOM fiscal 2024**: "The acquisition of Pioneer Natural Resources was executed via a $63 billion stock issuance (545 million shares) and $5 billion debt assumption, expanding the Corporation’s upstream portfolio."
  - amount in the note: $63 billion | metric: None | period: fiscal 2024
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **XOM fiscal 2025**: "Exxon Mobil's fiscal 2025 results reflect a mixed performance, with earnings boosted by $0.4 billion from higher base volumes due to reduced maintenance, and an additional $0.6 billion from favorable "
  - amount in the note: $0.6 billion | metric: None | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **XOM fiscal 2024**: "Capital expenditures totaled $21.9 billion, up $3.5 billion from 2022, with proceeds from asset sales and investments totaling $4.1 billion."
  - amount in the note: $4.1 billion | metric: None | period: fiscal 2024
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **AAPL fiscal 2025**: "Apple executed a $100B share repurchase program, repurchasing $89.3B in stock and paying $15.4B in dividends in 2025."
  - amount in the note: $89.3B | metric: None | period: 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=10-K

- [ ] **XOM fiscal 2024**: "Exxon Mobil reported fiscal 2024 earnings impacted by $490 million from higher advantaged project spending and inflation, while margins declined by $3.51 billion primarily due to lower industry refini"
  - amount in the note: $490 million | metric: None | period: fiscal 2024
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **PG fiscal 2026**: "Liquidity remains stable, with $8.9 billion in cash held overseas and $8.0 billion in undrawn credit facilities, though current liabilities exceeded current assets by $12.5 billion."
  - amount in the note: $12.5 billion | metric: None | period: fiscal 2026
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **WMT fiscal 2026**: "Short-term borrowings climbed to $6.6 billion at a lower 4.0% average rate, supported by $15.0 billion in undrawn credit lines."
  - amount in the note: $15.0 billion | metric: None | period: fiscal 2026
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

## Part 2: sentences

- [ ] **WMT fiscal 2025**: "Membership and other income rose $1.0 billion, largely from global membership fee growth."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: Membership and other income increased $0.6 billion and $0.1 billion for fiscal 2025 and fiscal 2024, primarily driven by growth in membership fee income from Walmart+ and recycling income.

- [ ] **WMT fiscal 2026**: "Membership income rose $0.3 billion, led by global membership fee growth."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: Membership and other income increased $0.3 billion and $1.0 billion for fiscal 2026 and 2025, respectively, primarily driven by growth in membership fee revenue globally, partially offset by decreases in certain other income items, including a reduction in recycling income in fiscal 2026.

- [ ] **WMT fiscal 2025**: "The company also maintains $37.2 billion in unrecorded purchase obligations, with $15.9 billion due within a year."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: As of January 31, 2025, the Company has $37.2 billion of unrecorded purchase obligations outstanding, of which $15.9 billion is due within one year. Purchase obligations include legally binding contracts, such as firm commitments for inventory and utility purchases, as well as commitments to make ca

- [ ] **XOM fiscal 2025**: "Notably, corporate and financing expenses surged to $3.6 billion in 2025 from $1.4 billion in 2024, primarily driven by elevated financing costs."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: Corporate and Financing expenses were $3.6 billion in 2025 compared to $1.4 billion in 2024, with the increase mainly due to higher financing costs.

- [ ] **NFLX fiscal 2024**: "Operating cash flow improved due to a 61% surge in net income to $3,304 million and favorable working capital changes, though offset by a $3,862 million (29%) rise in content asset payments to $17,003 million."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: Net cash provided by operating activities for the year ended December 31, 2024 increased $87 million as compared to the year ended December 31, 2023, primarily driven by a $3,304 million or 61% increase in net income, an increase in adjustments for non-cash expenses, and favorable changes in working

- [ ] **XOM fiscal 2024**: "Additional earnings of $120 million arose from favorable divestments, tempered by tax and foreign exchange pressures."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: Other – All other items increased earnings by $120 million, mainly driven by favorable impacts from divestments, partially offset by unfavorable tax and foreign exchange impacts.

- [ ] **AAPL fiscal 2025**: "The effective tax rate declined due to a $10.7B reduction in income tax provisions, offset by valuation changes and higher foreign earnings taxation."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: The Company’s effective tax rate for 2025 was lower compared to 2024 due to a $10.7 billion year-over-year decrease in the provision for income taxes related to the State Aid Decision (refer to Note 7, “Income Taxes” in the Notes to Consolidated Financial Statements in Part II, Item 8 of this Form 1

- [ ] **PG fiscal 2026**: "Gross margin pressure stemmed from unfavorable mix and higher commodities, offset by savings."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: Net earnings decreased 3% to $1.5 billion due to a 160 basis-point decline in net earnings margin, partially offset by an increase in net sales. Net earnings margin decreased due to a decrease in gross margin and an increase in the effective tax rate, partially offset by an decrease in SG&A as a per

- [ ] **AAPL fiscal 2026**: "Fixed-rate debt totals $78.7 billion, with $10.0 billion due within 12 months, alongside $34.4 billion in future interest obligations."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: As of September 26, 2026, the Company had outstanding fixed-rate notes with varying maturities for an aggregate principal amount of $78.7 billion (collectively the “Notes”), with $10.0 billion payable within 12 months. Future interest payments associated with the Notes total $34.4 billion, with $2.4

- [ ] **AAPL fiscal 2026**: "Apple’s fiscal 2026 results highlight robust liquidity and strategic capital allocation."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Unless otherwise stated, all information presented herein is based on the Company’s fiscal calendar, and references to particular years, quarters, months or periods refer to the Company’s fiscal years ended in September and the associated quarters, months and periods of those fiscal years. Each of t

- [ ] **AAPL fiscal 2025**: "Apple’s fiscal 2025 reflected strong capital allocation strategies, with the company repurchasing $89.3 billion of its common stock under a $100 billion share buyback program announced in May 2025."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: In May 2025, the Company announced a new share repurchase program of up to $100 billion and raised its quarterly dividend from $0.25 to $0.26 per share beginning in May 2025. During 2025, the Company repurchased $89.3 billion of its common stock and paid dividends and dividend equivalents of $15.4 b

- [ ] **NFLX fiscal 2025**: "Debt net of costs fell by $1,120 million, though upcoming principal and interest obligations total $1,690 million over the next 12 months."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Debt, net of debt issuance costs and discounts, decreased $1,120 million primarily due to approximately $1,833 million in repayments of debt, partially offset by the remeasurement of our Euro-denominated notes in the year ended December 31, 2025. The amount of principal and interest on our outstandi

- [ ] **NFLX fiscal 2025**: "Additionally, Netflix faces significant future obligations for unknown titles, projected to range between $1 billion and $4 billion over the next three years."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Traditional film output deals, or certain TV series license agreements where the number of seasons to be aired is unknown, are examples of these types of agreements. The contractual obligations table above does not include any estimated obligation for the unknown future titles, payment for which cou

- [ ] **XOM fiscal 2024**: "Exxon Mobil reported fiscal 2024 earnings impacted by $490 million from higher advantaged project spending and inflation, while margins declined by $3.51 billion primarily due to lower industry refining margins, partially offset by stronger marketing margins."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Margin – Margins decreased earnings by $3,510 million, mainly driven by industry refining margins which declined from 2022 highs, partially offset by stronger marketing margins.

- [ ] **AAPL fiscal 2025**: "With $132.4B in cash and marketable securities, Apple's liquidity supports its $2.6B lease obligations due within 12 months and the $8.8B deemed repatriation tax payable."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: As of September 27, 2025, the balance of the deemed repatriation tax payable imposed by the U.S. Tax Cuts and Jobs Act of 2017 (“TCJA”) was $8.8 billion, which was payable within 12 months.

- [ ] **WMT fiscal 2025**: "However, net cash used in financing activities increased by $1.4 billion due to higher share repurchases and debt issuances, compared to a $3.6 billion decrease in fiscal 2024."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Net cash used in financing activities generally consisted of debt transactions, dividends paid, repurchases of Company stock and transactions with noncontrolling interest shareholders. Fiscal 2025 net cash used in financing activities increased $1.4 billion when compared to the previous fiscal year.

- [ ] **PG fiscal 2026**: "Procter & Gamble’s fiscal 2026 results reflected mixed performance."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: plans: The Procter & Gamble 1992 Stock Plan; The Procter & Gamble 2001 Stock and Incentive Compensation Plan; The Procter & Gamble 2003 Non-Employee Directors' Stock Plan; The Procter & Gamble 2009 Stock and Incentive Compensation Plan; The Procter & Gamble 2014 Stock and Incentive Compensation Plan

- [ ] **WMT fiscal 2025**: "Financing activities saw higher share repurchases and debt issuance lapses, increasing net cash used by $1.4 billion YoY."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Net cash used in financing activities generally consisted of debt transactions, dividends paid, repurchases of Company stock and transactions with noncontrolling interest shareholders. Fiscal 2025 net cash used in financing activities increased $1.4 billion when compared to the previous fiscal year.

- [ ] **XOM fiscal 2024**: "These figures underscore Exxon’s strategic shift toward scaled production growth amid disciplined capital deployment."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: The Corporation has an active asset management program in which nonstrategic assets are considered for divestment. The asset management program includes a disciplined, regular review to ensure assets are contributing to the Corporation’s strategic objectives.

- [ ] **NFLX fiscal 2025**: "Interest expense rose to $716 million, largely due to elevated amortization of debt issuance costs, including $60 million related to WBD transaction financing."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Interest expense primarily consists of interest on our Notes of $716 million for the year ended December 31, 2025. The increase in interest expense for the year ended December 31, 2025 as compared to the year ended December 31, 2024 was primarily driven by higher amortization of debt issuance costs,

- [ ] **WMT fiscal 2026**: "For fiscal 2026, Walmart reported a significant increase in net cash provided by operating activities, rising by $5.1 billion to $22.3 billion, driven by higher operating income, reduced cash tax payments, and favorable payment timing."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Net cash provided by operating activities increased $5.1 billion for fiscal 2026 when compared to the previous fiscal year. The increase is primarily due to an increase in cash provided by operating income, lower cash tax payments and timing of certain payments. The increase in net cash provided by 

- [ ] **NFLX fiscal 2025**: "The company repurchased 86.5 million shares for $9.1 billion, leaving $8.0 billion available under its share repurchase authorization, as it continues to deploy capital strategically."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: We are not obligated to repurchase any specific number of shares, and the timing and actual number of shares repurchased will depend on a variety of factors, including our stock price, general economic, business and market conditions, and alternative investment opportunities. We may discontinue any 

- [ ] **PG fiscal 2025**: "Fabric & Home Care maintained $29.6 billion in net sales, while Beauty declined 2% to $15.0 billion due to weaker SK-II performance and volume declines."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Fabric & Home Care net sales were unchanged at $29.6 billion driven by favorable product mix of 1%, offset by unfavorable foreign exchange of 1%. Unit volume was unchanged. Excluding the impact of foreign exchange and acquisitions and divestitures, organic sales increased 2%. Global market share of 

- [ ] **WMT fiscal 2026**: "Short-term borrowings climbed to $6.6 billion at a lower 4.0% average rate, supported by $15.0 billion in undrawn credit lines."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Short-term borrowings consist of commercial paper and lines of credit. Short-term borrowings as of January 31, 2026 and 2025 were $ 6.6 billion and $ 3.1 billion, respectively, with weighted-average interest rates of 4.0 % and 5.3 %, respectively.

- [ ] **AAPL fiscal 2025**: "Apple's fiscal 2025 results reveal a $56.2B manufacturing obligation ($55.4B due within 12 months) and $14.8B in other purchase obligations ($7.0B payable within 12 months), primarily for capital assets and supplier arrangements."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: The Company’s other purchase obligations primarily consist of noncancelable obligations to acquire capital assets, including assets related to product manufacturing, and noncancelable obligations related to supplier arrangements, licensed intellectual property and content, and distribution rights. A

- [ ] **AAPL fiscal 2026**: "Shareholder returns were aggressive, with $85.8 billion in buybacks and $15.7 billion in dividends ($0.27 per share), augmented by a new $100 billion repurchase program."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: In April 2026, the Company announced a new share repurchase program of up to $100 billion and raised its quarterly dividend from $0.26 to $0.27 per share beginning in May 2026. During 2026, the Company repurchased $85.8 billion of its common stock and paid dividends and dividend equivalents of $15.7

- [ ] **WMT fiscal 2025**: "Total revenues grew 5.1% to $32.9 billion, driven by a 5.0% increase in net sales—primarily from strong comparable sales in U.S. segments and international markets, boosted by eCommerce, grocery, and health & wellness growth."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Our total revenues increased $32.9 billion or 5.1% and $36.8 billion or 6.0% for fiscal 2025 and 2024, respectively, when compared to the previous fiscal year. These increases in revenues were primarily due to increases in net sales, which increased $31.9 billion or 5.0% and $36.8 billion or 6.1% fo

- [ ] **PG fiscal 2025**: "Liquidity remains strong, with $8.1 billion in cash from foreign subsidiaries and a plan to cover short-term obligations via operational cash flow."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: At June 30, 2025, our current liabilities exceeded current assets by $10.7 billion, largely due to accounts payable, short-term borrowings and debt due within one year. We anticipate being able to support our short-term liquidity and operating needs largely through cash generated from operations. Th

- [ ] **PG fiscal 2026**: "Liquidity remains stable, with $8.9 billion in cash held overseas and $8.0 billion in undrawn credit facilities, though current liabilities exceeded current assets by $12.5 billion."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: We maintain bank credit facilities to support our ongoing commercial paper program. The current facility is an $8.0 billion facility split between a $3.2 billion five-year facility and a $4.8 billion 364-day facility, which expire in October 2030 and October 2026, respectively. Both facilities can b

- [ ] **XOM fiscal 2024**: "Exxon Mobil’s fiscal 2024 results reflect significant growth investments and operational scaling."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Exxon Mobil Corporation's divisions and affiliates have many names, including ExxonMobil , Exxon , Esso, Mobil or XTO . For convenience and simplicity, in this report the terms ExxonMobil, Exxon, Esso, Mobil, and XTO , as well as terms like Corporation , Company , our , we, and its , are sometimes u

- [ ] **PG fiscal 2025**: "Net sales rose 0.3% to $84.3 billion, with organic sales up 2%, driven by low single-digit growth across all segments except Beauty, which declined low single digits."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: • Net sales increased $245 million to $84.3 billion versus the prior year. Net sales increased low single digits in Health Care and was unchanged in Grooming, Fabric & Home Care and Baby, Feminine & Family Care. Net Sales declined low single digits in Beauty. Organic sales, which exclude the impact 

- [ ] **PG fiscal 2025**: "Despite a $1.3 billion impairment charge on Gillette assets in fiscal 2024, the company maintained market share gains in Fabric & Home Care (up 0.1 points) while Beauty declined by 0.3 points."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Operating income increased $1.9 billion, or 10%, to $20.5 billion and operating margin increased 220 basis points to 24.3% due primarily to the decrease in SG&A and the non-cash impairment charge of $1.3 billion ($1.0 billion after tax) on the Gillette intangible asset in the prior year. For further

- [ ] **XOM fiscal 2024**: "The $568 million issuance for entity sales further highlights ongoing portfolio adjustments."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Includes $ 568 million issued to facilitate the sale of an entity where the buyer assumed the debt upon closing; no longer on the Consolidated Balance Sheet at the end of 2023.

