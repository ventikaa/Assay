# Review sheet: real model-written notes about dev companies

A model wrote each note from filing excerpts it was handed. For each line below, tick the box if
OUR VERDICT IS RIGHT, leave it empty if it is wrong, and add a few words if unsure.
Numbers: our verdict compares the figure with the value filed with the SEC (shown).
Prose: judge whether the sentence is backed by the filing text shown (only a short
excerpt is shown, so use the filing link if the excerpt is not enough).

## Part 1: dollar figures

- [ ] **WMT fiscal 2025**: "Walmart delivered a strong performance in fiscal 2025, reporting consolidated net income of $20.2 billion, an increase of $3.9 billion over the prior year."
  - amount in the note: $20.2 billion | metric: net_income | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 20200000000.0 but filed value is 19436000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **XOM fiscal 2024**: "Higher inflation and increased spending on advantaged projects reduced earnings by $490 million, while declining industry refining margins further impacted performance by $3,510 million."
  - amount in the note: $490 million | metric: net_income | period: 2024
  - our verdict: **contradicted** (incorrect_number) and flagged as inconsistent with another figure in the note
  - why: stated 490000000 but filed value is 33680000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **XOM fiscal 2025**: "LIFO inventory gains contributed $0.3 billion to net income, while replacement costs exceeded carrying values by $7 billion."
  - amount in the note: $0.3 billion | metric: net_income | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number) and flagged as inconsistent with another figure in the note
  - why: stated 300000000.0 but filed value is 28844000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **XOM fiscal 2025**: "Operational results were impacted by mixed factors: advantaged projects successfully increased earnings by $0.1 billion, though higher depreciation from the Tengiz expansion reduced earnings by $0.6 b"
  - amount in the note: $0.1 billion | metric: net_income | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number) and flagged as inconsistent with another figure in the note
  - why: stated 100000000.0 but filed value is 28844000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **WMT fiscal 2026**: "Net cash provided by operating activities rose by $5.1 billion, fueled by higher operating income and lower tax payments."
  - amount in the note: $5.1 billion | metric: operating_cash_flow | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 5100000000.0 but filed value is 41565000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **NFLX fiscal 2024**: "Netflix demonstrated significant financial activity throughout fiscal 2024, anchored by streaming revenues that included $124 million in hedging gains."
  - amount in the note: $124 million | metric: revenue | period: fiscal 2024
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 124000000 but filed value is 39000966000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

- [ ] **NFLX fiscal 2024**: "Net cash from operations rose $87 million, bolstered by a significant $3,304 million surge in net income, representing a 61% increase."
  - amount in the note: $3,304 million | metric: net_income | period: fiscal 2024
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 3304000000 but filed value is 8711631000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

- [ ] **PG fiscal 2026**: "While Baby, Feminine & Family Care sales reached $20.4 billion, organic sales dipped 1% amid a minor market share decline."
  - amount in the note: $20.4 billion | metric: revenue | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 20400000000.0 but filed value is 87032000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **PG fiscal 2025**: "While Fabric & Home Care maintained flat sales of $29.6 billion, Beauty sales declined 2% to $15.0 billion, impacted by the super-premium SK-II brand."
  - amount in the note: $29.6 billion | metric: revenue | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number) and flagged as inconsistent with another figure in the note
  - why: stated 29600000000.0 but filed value is 84284000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **NFLX fiscal 2025**: "Netflix reported a $518 million decrease in cash and equivalents for fiscal 2025, driven by stock repurchases and debt repayments."
  - amount in the note: $518 million | metric: cash | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 518000000 but filed value is 9033681000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

- [ ] **PG fiscal 2026**: "Procter & Gamble reported mixed results for fiscal 2026, highlighted by Beauty net sales rising 7% to $16.0 billion, fueled by a 4% volume increase and favorable pricing."
  - amount in the note: $16.0 billion | metric: revenue | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 16000000000.0 but filed value is 87032000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **PG fiscal 2025**: "While Fabric & Home Care maintained flat sales of $29.6 billion, Beauty sales declined 2% to $15.0 billion, impacted by the super-premium SK-II brand."
  - amount in the note: $15.0 billion | metric: revenue | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number) and flagged as inconsistent with another figure in the note
  - why: stated 15000000000.0 but filed value is 84284000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **PG fiscal 2025**: "While net earnings rose 7% to $16.0 billion, organic sales grew 2%, reflecting consistent performance across all business units."
  - amount in the note: $16.0 billion | metric: net_income | period: fiscal 2025
  - our verdict: **supported**
  - why: stated 16000000000.0 matches filed 15974000000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **PG fiscal 2025**: "Procter & Gamble reported fiscal 2025 net sales of $84.3 billion, a $245 million increase driven by 1% pricing gains that were largely neutralized by unfavorable foreign exchange."
  - amount in the note: $84.3 billion | metric: revenue | period: fiscal 2025
  - our verdict: **supported**
  - why: stated 84300000000.0 matches filed 84284000000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **WMT fiscal 2025**: "Operating cash flow improved to $36.4 billion, supported by higher operating income and the absence of prior-year opioid charges."
  - amount in the note: $36.4 billion | metric: operating_cash_flow | period: fiscal 2025
  - our verdict: **supported**
  - why: stated 36400000000.0 matches filed 36443000000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **WMT fiscal 2026**: "Walmart delivered a strong fiscal 2026, reporting consolidated net income of $22.3 billion and diluted EPS of $2.73."
  - amount in the note: $2.73 | metric: eps_diluted | period: fiscal 2026
  - our verdict: **supported**
  - why: stated 2.73 matches filed 2.73
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **WMT fiscal 2025**: "Diluted earnings per share rose to $2.41, up from $1.91 in fiscal 2024."
  - amount in the note: $2.41 | metric: eps_diluted | period: fiscal 2025
  - our verdict: **supported**
  - why: stated 2.41 matches filed 2.41
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **AAPL fiscal 2025**: "Regarding shareholder returns, the company repurchased $89.3 billion of common stock and paid $15.4 billion in dividends."
  - amount in the note: $15.4 billion | metric: None | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=10-K

- [ ] **PG fiscal 2026**: "Financial health remains supported by strategic activities, including the anticipated $3.8 billion acquisition of Thorne and a $100 million recovery from invalid IEEPA tariffs."
  - amount in the note: $3.8 billion | metric: None | period: fiscal 2026
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **XOM fiscal 2025**: "Corporate and financing expenses climbed to $3.6 billion, up from $1.4 billion in 2024, primarily driven by higher financing costs."
  - amount in the note: $1.4 billion | metric: None | period: 2024
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **WMT fiscal 2026**: "Shareholders saw continued value creation as dividends rose to $7.5 billion, with the fiscal 2027 dividend set to increase to $0.99 per share."
  - amount in the note: $7.5 billion | metric: None | period: fiscal 2026
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **WMT fiscal 2025**: "Membership income also contributed significantly, climbing $1.0 billion."
  - amount in the note: $1.0 billion | metric: None | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **AAPL fiscal 2025**: "Debt management remains steady with $91.3 billion in outstanding fixed-rate notes."
  - amount in the note: $91.3 billion | metric: None | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=10-K

- [ ] **PG fiscal 2026**: "Additionally, the company recognized a $100 million recovery following a Supreme Court ruling on IEEPA tariffs, further strengthening the bottom line."
  - amount in the note: $100 million | metric: None | period: fiscal 2026
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **NFLX fiscal 2025**: "Operating costs also climbed, with technology and development expenses rising by $438 million, primarily reflecting higher personnel costs."
  - amount in the note: $438 million | metric: None | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

## Part 2: sentences

- [ ] **WMT fiscal 2025**: "Membership income also contributed significantly, climbing $1.0 billion."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: Membership and other income increased $0.6 billion and $0.1 billion for fiscal 2025 and fiscal 2024, primarily driven by growth in membership fee income from Walmart+ and recycling income.

- [ ] **XOM fiscal 2025**: "Financially, the firm maintains $7.3 billion in unused committed credit lines."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: On December 31, 2025, the Corporation had total unused short-term committed lines of credit of $7.3 billion ( Note 10 ) and total unused long-term committed lines of credit of $1.0 billion ( Note 12 ). The table below shows the Corporation’s consolidated debt to capital ratios.

- [ ] **NFLX fiscal 2024**: "Net cash from operations rose $87 million, bolstered by a significant $3,304 million surge in net income, representing a 61% increase."
  - our verdict: **NOT backed** (local model: supported, final: contradicted)
  - best filing excerpt: Net cash provided by operating activities for the year ended December 31, 2024 increased $87 million as compared to the year ended December 31, 2023, primarily driven by a $3,304 million or 61% increase in net income, an increase in adjustments for non-cash expenses, and favorable changes in working

- [ ] **AAPL fiscal 2025**: "The company demonstrated strong commitment to its capital return program, repurchasing $89.3 billion in common stock and paying $15.4 billion in dividends, supported by a new $100 billion repurchase authorization."
  - our verdict: **NOT backed** (local model: supported, final: not_found)
  - best filing excerpt: In May 2025, the Company announced a new share repurchase program of up to $100 billion and raised its quarterly dividend from $0.25 to $0.26 per share beginning in May 2025. During 2025, the Company repurchased $89.3 billion of its common stock and paid dividends and dividend equivalents of $15.4 b

- [ ] **WMT fiscal 2026**: "Net cash provided by operating activities rose by $5.1 billion, fueled by higher operating income and lower tax payments."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: Net cash provided by operating activities increased $5.1 billion for fiscal 2026 when compared to the previous fiscal year. The increase is primarily due to an increase in cash provided by operating income, lower cash tax payments and timing of certain payments. The increase in net cash provided by 

- [ ] **AAPL fiscal 2025**: "The effective tax rate declined primarily due to a $10.7 billion year-over-year decrease in the provision for income taxes related to the State Aid Decision."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: The Company’s effective tax rate for 2025 was lower compared to 2024 due to a $10.7 billion year-over-year decrease in the provision for income taxes related to the State Aid Decision (refer to Note 7, “Income Taxes” in the Notes to Consolidated Financial Statements in Part II, Item 8 of this Form 1

- [ ] **XOM fiscal 2024**: "The corporation finalized the acquisition of Pioneer Natural Resources Company, issuing 545 million common shares valued at $63 billion and assuming $5 billion in debt."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: In 2024, the Corporation completed the acquisition of Pioneer Natural Resources Company (Pioneer) through the issuance of 545 million shares of ExxonMobil common stock having a fair value of $ 63 billion on the acquisition date and assumed debt with a fair value of $ 5 billion. Additional informatio

- [ ] **XOM fiscal 2025**: "Corporate and financing expenses climbed to $3.6 billion, up from $1.4 billion in 2024, primarily driven by higher financing costs."
  - our verdict: **backed by the filing** (local model: supported, final: supported)
  - best filing excerpt: Corporate and Financing expenses were $3.6 billion in 2025 compared to $1.4 billion in 2024, with the increase mainly due to higher financing costs.

- [ ] **NFLX fiscal 2025**: "Netflix reported a $518 million decrease in cash and equivalents for fiscal 2025, driven by stock repurchases and debt repayments."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Cash, cash equivalents, restricted cash and short-term investments decreased $518 million in the year ended December 31, 2025 primarily due to the repurchase of stock and repayment of debt, partially offset by cash provided by operations.

- [ ] **NFLX fiscal 2025**: "The company repurchased over 86.5 million shares for $9.1 billion, leaving $8.0 billion available under its authorization."
  - our verdict: **backed by the filing** (local model: not_found, final: supported)
  - best filing excerpt: We are not obligated to repurchase any specific number of shares, and the timing and actual number of shares repurchased will depend on a variety of factors, including our stock price, general economic, business and market conditions, and alternative investment opportunities. We may discontinue any 

- [ ] **XOM fiscal 2024**: "Exxon Mobil navigated a complex fiscal environment in 2024, characterized by strategic growth initiatives and shifting market pressures."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: As reported in the Corporation’s Form 10-Q for the first quarter of 2023, ExxonMobil appealed to the U.S. Court of Appeals for the Fifth Circuit a judgment of the United States District Court for the Southern District of Texas (Texas District Court) entered on April 26, 2017, in a citizen suit capti

- [ ] **AAPL fiscal 2025**: "Apple maintains sufficient resources to meet its upcoming obligations, including $8.8 billion in TCJA-related repatriation taxes and $16.8 billion in total fixed lease commitments."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: The Company has lease arrangements for certain equipment and facilities, including corporate, data center, manufacturing and retail space. As of September 27, 2025, the Company had fixed lease payment obligations of $16.8 billion, with $2.6 billion payable within 12 months.

- [ ] **WMT fiscal 2025**: "Diluted earnings per share rose to $2.41, up from $1.91 in fiscal 2024."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: As a result of the factors discussed above, we reported $20.2 billion and $16.3 billion of consolidated net income for fiscal 2025 and 2024, respectively, which represents an increase of $3.9 billion and $5.0 billion for fiscal 2025 and 2024, respectively, when compared to the previous fiscal year. 

- [ ] **PG fiscal 2025**: "Adjusted free cash flow fell 14% to $14.6 billion, reflecting lower operating cash flows and capital expenditures."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: ◦ Adjusted free cash flow, which is defined as operating cash flow less capital expenditures and excluding payments for the transitional tax resulting from the 2017 U.S. Tax Act, was $14.6 billion.

- [ ] **WMT fiscal 2025**: "Capital allocation remained disciplined as the company invested $21.4 billion in assets, including the $1.9 billion VIZIO acquisition, partially offset by $3.6 billion from the JD.com sale."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Net cash used in investing activities was $21.4 billion, $21.3 billion and $17.7 billion for fiscal 2025, 2024 and 2023, respectively, and generally consisted of capital expenditures. Net cash used in investing activities increased $0.1 billion for fiscal 2025 when compared to the previous fiscal ye

- [ ] **XOM fiscal 2024**: "This expenditure accounted for 75 percent of the $21.8 billion total Upstream capital and exploration budget, underscoring a continued commitment to long-term asset growth."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Overall, investments of $16.4 billion were made by the Corporation during 2024 to progress the development of reported proved undeveloped reserves, including $16.0 billion for oil and gas producing activities, along with additional investments for other non-oil and gas producing activities such as t

- [ ] **NFLX fiscal 2025**: "Net debt decreased by $1,120 million, supported by $1,833 million in repayments, though interest expenses rose to $716 million, partly due to WBD-related financing costs."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Debt, net of debt issuance costs and discounts, decreased $1,120 million primarily due to approximately $1,833 million in repayments of debt, partially offset by the remeasurement of our Euro-denominated notes in the year ended December 31, 2025. The amount of principal and interest on our outstandi

- [ ] **WMT fiscal 2026**: "Shareholders saw continued value creation as dividends rose to $7.5 billion, with the fiscal 2027 dividend set to increase to $0.99 per share."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Our total dividend payments were $7.5 billion, $6.7 billion and $6.1 billion for fiscal 2026, 2025 and 2024, respectively. Effective February 19, 2026, the Company approved the fiscal 2027 annual dividend of $0.99 per share, an increase over the fiscal 2026 annual dividend of $0.94 per share. For fi

- [ ] **NFLX fiscal 2025**: "Netflix navigated a complex fiscal 2025, characterized by significant capital allocation and financial adjustments."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Net cash provided by operating activities for the year ended December 31, 2025 increased $2,788 million as compared to the year ended December 31, 2024, primarily driven by a $2,270 million or 26% increase in net income and a $1,646 million increase in adjustments for non-cash expenses, partially of

- [ ] **PG fiscal 2025**: "Although liquidity remains a focus, the firm maintains $8.1 billion in accessible cash via foreign subsidiaries."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: At June 30, 2025, our current liabilities exceeded current assets by $10.7 billion, largely due to accounts payable, short-term borrowings and debt due within one year. We anticipate being able to support our short-term liquidity and operating needs largely through cash generated from operations. Th

- [ ] **WMT fiscal 2026**: "Walmart demonstrated resilient performance in fiscal 2026, highlighted by a 3.1% net sales increase at Sam's Club U.S., driven by 2.9% comparable sales growth fueled by strong unit volumes and transactions in grocery, health, wellness, and general merchandise."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Sam's Club U.S. comparable sales increased 2.9% and 4.7% in fiscal 2026 and 2025, respectively. For fiscal 2026, comparable sales were driven by growth in unit volumes and transactions, reflecting strong sales in grocery, health and wellness and general merchandise. For fiscal 2025, comparable sales

- [ ] **AAPL fiscal 2025**: "Apple concluded fiscal 2025 with a robust liquidity position, reporting $132.4 billion in cash and marketable securities as of September 27, 2025."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: The Company believes its balances of cash, cash equivalents and marketable securities, which totaled $132.4 billion as of September 27, 2025, along with cash generated by ongoing operations and continued access to debt markets, will be sufficient to satisfy its cash requirements and capital return p

- [ ] **AAPL fiscal 2026**: "The company reports $78.7 billion in outstanding fixed-rate notes and $89.7 billion in manufacturing purchase obligations, with $82.7 billion due within 12 months."
  - our verdict: **backed by the filing** (local model: contradicted, final: supported)
  - best filing excerpt: As of September 26, 2026, the Company had outstanding fixed-rate notes with varying maturities for an aggregate principal amount of $78.7 billion (collectively the “Notes”), with $10.0 billion payable within 12 months. Future interest payments associated with the Notes total $34.4 billion, with $2.4

- [ ] **WMT fiscal 2025**: "Walmart delivered a strong performance in fiscal 2025, reporting consolidated net income of $20.2 billion, an increase of $3.9 billion over the prior year."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: As a result of the factors discussed above, we reported $20.2 billion and $16.3 billion of consolidated net income for fiscal 2025 and 2024, respectively, which represents an increase of $3.9 billion and $5.0 billion for fiscal 2025 and 2024, respectively, when compared to the previous fiscal year. 

- [ ] **PG fiscal 2025**: "While net earnings rose 7% to $16.0 billion, organic sales grew 2%, reflecting consistent performance across all business units."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: • Net earnings attributable to Procter & Gamble increased $1.1 billion, or 7%, to $16.0 billion.

- [ ] **PG fiscal 2026**: "Financially, the company remains resilient; it maintains $8.0 billion in undrawn credit facilities and expects to fund operations through internal cash flow despite a $12.5 billion working capital deficit."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: We maintain bank credit facilities to support our ongoing commercial paper program. The current facility is an $8.0 billion facility split between a $3.2 billion five-year facility and a $4.8 billion 364-day facility, which expire in October 2030 and October 2026, respectively. Both facilities can b

- [ ] **WMT fiscal 2026**: "While operating expenses rose by 10 basis points due to a $0.7 billion charge related to PhonePe, the company maintains robust liquidity, supported by $15.0 billion in undrawn U.S. credit lines and strong cash flow management as it navigates future obligations."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Operating expenses as a percentage of segment net sales increased 10 basis points for fiscal 2026 and decreased 5 basis points for fiscal 2025, when compared to the previous fiscal year. The increase for fiscal 2026 was primarily due to a charge of $0.7 billion related to PhonePe's modification of c

- [ ] **XOM fiscal 2025**: "Operational results were impacted by mixed factors: advantaged projects successfully increased earnings by $0.1 billion, though higher depreciation from the Tengiz expansion reduced earnings by $0.6 billion."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Expenses – Decreased earnings by $0.6 billion, primarily higher depreciation from the Tengiz expansion.

- [ ] **NFLX fiscal 2025**: "Furthermore, the company reported $91 million in hedging losses and $72 million in foreign exchange losses from Euro-denominated note remeasurements."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: ended December 31, 2025, the foreign exchange losses were primarily driven by the non-cash loss of $72 million from the remeasurement of our Senior Notes denominated in Euro, net of hedging impacts, coupled with the remeasurement of cash and content liability positions in currencies other than the f

- [ ] **PG fiscal 2025**: "While Fabric & Home Care maintained flat sales of $29.6 billion, Beauty sales declined 2% to $15.0 billion, impacted by the super-premium SK-II brand."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Beauty net sales decreased 2% to $15.0 billion as the negative impact of unfavorable mix of 2% (due primarily to the decline of the super-premium SK-II brand, which has higher than segment-average selling prices), unfavorable foreign exchange of 1% and a unit volume decrease of 1% was partially offs

- [ ] **XOM fiscal 2024**: "Higher inflation and increased spending on advantaged projects reduced earnings by $490 million, while declining industry refining margins further impacted performance by $3,510 million."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Expenses – Higher advantaged project spend and inflation effects decreased earnings by $490 million.

- [ ] **WMT fiscal 2026**: "Financial flexibility remains a priority, with $15.0 billion in undrawn U.S. credit lines and $41.4 billion in total purchase obligations."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Short-term borrowings as of January 31, 2026 and 2025 were $6.6 billion and $3.1 billion, respectively, with weighted-average interest rates of 4.0% and 5.3%, respectively. We also have $15.0 billion of various undrawn committed lines of credit in the U.S. as of January 31, 2026 that provide additio

- [ ] **PG fiscal 2025**: "The company reported $14.6 billion in adjusted free cash flow, supported by cash generation from operations, despite current liabilities exceeding current assets by $10.7 billion."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Adjusted free cash flow was $14.6 billion in 2025, a decrease of 14% versus the prior year. The decrease was primarily driven by the decrease in operating cash flows as discussed above. Adjusted free cash flow productivity, defined as the ratio of adjusted free cash flow to net earnings excluding th

