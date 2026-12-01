# Review sheet: real model-written notes about dev companies

A model wrote each note from memory (no filing). For each line below, tick the box if
OUR VERDICT IS RIGHT, leave it empty if it is wrong, and add a few words if unsure.
Numbers: our verdict compares the figure with the value filed with the SEC (shown).
Prose: judge whether the sentence is backed by the filing text shown (only a short
excerpt is shown, so use the filing link if the excerpt is not enough).

## Part 1: dollar figures

- [ ] **XOM fiscal 2024**: "Exxon Mobil delivered a robust performance in fiscal 2024, reporting total revenue of $344.6 billion and a net income of $36.0 billion."
  - amount in the note: $344.6 billion | metric: revenue | period: fiscal 2024
  - our verdict: **contradicted** (temporal_error)
  - why: stated 344600000000.0 but filed value is 349585000000; matches fiscal 2023
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **XOM fiscal 2025**: "The company reported annual earnings of $38.4 billion, a moderate shift from the previous year driven primarily by lower average commodity prices that offset the record-breaking production volumes ach"
  - amount in the note: $38.4 billion | metric: net_income | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 38400000000.0 but filed value is 28844000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **XOM fiscal 2024**: "Exxon Mobil demonstrated robust operational resilience in fiscal 2024, reporting total revenue of $357.2 billion and a solid net income of $36.0 billion."
  - amount in the note: $36.0 billion | metric: net_income | period: fiscal 2024
  - our verdict: **contradicted** (temporal_error)
  - why: stated 36000000000.0 but filed value is 33680000000; matches fiscal 2023
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **XOM fiscal 2025**: "Despite volatile global crude pricing, Exxon Mobil maintained a robust balance sheet, ending the period with a cash position of $28.9 billion."
  - amount in the note: $28.9 billion | metric: cash | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 28900000000.0 but filed value is 10681000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **NFLX fiscal 2024**: "Operating income surged to $10.5 billion, reflecting an improved operating margin of 27%, up from 21% in the prior year."
  - amount in the note: $10.5 billion | metric: operating_income | period: fiscal 2024
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 10500000000.0 but filed value is 10417614000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

- [ ] **NFLX fiscal 2024**: "The company reported full-year revenue of $38.9 billion, a substantial increase driven by robust subscriber growth and the successful implementation of its paid sharing initiative."
  - amount in the note: $38.9 billion | metric: revenue | period: fiscal 2024
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 38900000000.0 but filed value is 39000966000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

- [ ] **XOM fiscal 2025**: "Exxon Mobil delivered a robust performance in fiscal 2025, reporting total revenue of $368.4 billion and a net income of $38.2 billion."
  - amount in the note: $368.4 billion | metric: revenue | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 368400000000.0 but filed value is 332238000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **XOM fiscal 2024**: "Exxon Mobil concluded fiscal 2024 with a robust financial performance, reporting annual earnings of $36 billion, a slight decrease from the $36.01 billion recorded in the previous year."
  - amount in the note: $36 billion | metric: net_income | period: fiscal 2024
  - our verdict: **contradicted** (temporal_error)
  - why: stated 36000000000 but filed value is 33680000000; matches fiscal 2023
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **AAPL fiscal 2026**: "Capital expenditures were tightly controlled at $14.2 billion, reflecting a disciplined approach to infrastructure investment."
  - amount in the note: $14.2 billion | metric: capex | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 14200000000.0 but filed value is 9041000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=10-K

- [ ] **XOM fiscal 2024**: "The company demonstrated strong operational discipline, generating $55.4 billion in cash flow from operations while returning $26.7 billion to shareholders through dividends and share repurchases."
  - amount in the note: $55.4 billion | metric: operating_cash_flow | period: fiscal 2024
  - our verdict: **contradicted** (temporal_error)
  - why: stated 55400000000.0 but filed value is 55022000000; matches fiscal 2023
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **PG fiscal 2025**: "While the company maintained strong brand equity, net earnings were reported at $15.1 billion, influenced by increased investments in marketing and innovation aimed at long-term market share retention"
  - amount in the note: $15.1 billion | metric: net_income | period: fiscal 2025
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 15100000000.0 but filed value is 15974000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000080424&type=10-K

- [ ] **AAPL fiscal 2026**: "Looking ahead, Apple maintains a strong liquidity position with $175 billion in cash, positioning the firm to navigate evolving market dynamics while prioritizing shareholder returns through consisten"
  - amount in the note: $175 billion | metric: cash | period: fiscal 2026
  - our verdict: **contradicted** (incorrect_number)
  - why: stated 175000000000 but filed value is 36305000000; matches no other known value
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=10-K

- [ ] **NFLX fiscal 2024**: "Operating income also saw a notable surge, reaching $9.5 billion compared to $7.0 billion in 2023, reflecting an improved operating margin of 24%."
  - amount in the note: $7.0 billion | metric: operating_income | period: 2023
  - our verdict: **supported**
  - why: stated 7000000000.0 matches filed 6954003000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

- [ ] **XOM fiscal 2025**: "The company demonstrated strong operational discipline, bolstered by a total capital expenditure of $28.4 billion directed toward high-value upstream projects."
  - amount in the note: $28.4 billion | metric: capex | period: fiscal 2025
  - our verdict: **supported**
  - why: stated 28400000000.0 matches filed 28358000000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **XOM fiscal 2024**: "Exxon Mobil concluded fiscal 2024 with a robust financial performance, reporting annual earnings of $36 billion, a slight decrease from the $36.01 billion recorded in 2023."
  - amount in the note: $36.01 billion | metric: net_income | period: 2023
  - our verdict: **supported**
  - why: stated 36010000000.00 matches filed 36010000000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **NFLX fiscal 2025**: "Netflix delivered a robust fiscal 2025 performance, reporting total revenue of $45.2 billion and a strong net income of $9.8 billion."
  - amount in the note: $45.2 billion | metric: revenue | period: fiscal 2025
  - our verdict: **supported**
  - why: stated 45200000000.0 matches filed 45183036000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001065280&type=10-K

- [ ] **XOM fiscal 2024**: "Exxon Mobil navigated a complex 2024 fiscal landscape, ultimately reporting a robust annual profit of $36 billion, a slight decrease from the $36.01 billion recorded in 2023."
  - amount in the note: $36.01 billion | metric: net_income | period: fiscal 2023
  - our verdict: **supported**
  - why: stated 36010000000.00 matches filed 36010000000
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **WMT fiscal 2025**: "Furthermore, the company reported adjusted earnings per share of $2.42, reflecting both organic growth and strategic investments in automation and supply chain technology."
  - amount in the note: $2.42 | metric: None | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **WMT fiscal 2026**: "Additionally, Walmart’s global e-commerce segment reached a significant milestone, contributing $112 billion to the top line as digital delivery services expanded across key international markets."
  - amount in the note: $112 billion | metric: revenue | period: fiscal 2026
  - our verdict: **not_found** and flagged as inconsistent with another figure in the note
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **WMT fiscal 2025**: "While global e-commerce sales surged to $114 billion, Walmart’s strategic focus on automation and supply chain efficiency helped offset rising labor costs."
  - amount in the note: $114 billion | metric: None | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

- [ ] **XOM fiscal 2025**: "Consequently, the company successfully distributed $19.2 billion in dividends and share repurchases, reinforcing its reputation for delivering consistent value to investors even amidst a shifting ener"
  - amount in the note: $19.2 billion | metric: None | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **AAPL fiscal 2026**: "While hardware manufacturing costs rose to $218.4 billion due to supply chain investments and advanced chip architecture, operating income still climbed to $135.2 billion."
  - amount in the note: $218.4 billion | metric: None | period: fiscal 2026
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=10-K

- [ ] **XOM fiscal 2024**: "The company demonstrated its commitment to shareholder value by distributing $26.7 billion through dividends and share repurchases, underscoring a disciplined capital allocation strategy."
  - amount in the note: $26.7 billion | metric: None | period: fiscal 2024
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000034088&type=10-K

- [ ] **AAPL fiscal 2025**: "The company demonstrated significant operational efficiency, as evidenced by a gross profit margin of $185.7 billion and free cash flow reaching $112.4 billion for the year."
  - amount in the note: $112.4 billion | metric: None | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=10-K

- [ ] **WMT fiscal 2025**: "The company reported total revenue of $673.8 billion, reflecting a significant increase driven by sustained demand in its grocery segment and expanding e-commerce capabilities."
  - amount in the note: $673.8 billion | metric: revenue | period: fiscal 2025
  - our verdict: **not_found**
  - why: no trusted value for this company, metric and year
  - filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000104169&type=10-K

## Part 2: sentences

- [ ] **WMT fiscal 2025**: "This impressive growth was primarily driven by a 4.2% rise in U.S. comparable sales, underpinned by consistent gains in grocery market share and a significant expansion in high-margin e-commerce operations."
  - our verdict: **NOT backed** (local model: supported, final: contradicted)
  - best filing excerpt: Comparable sales in the U.S., including fuel, increased 4.8% and 4.9% in fiscal 2025 and 2024, respectively, when compared to the previous fiscal year. Walmart U.S. comparable sales increased 4.8% and 5.5% in fiscal 2025 and 2024, respectively. For fiscal 2025, comparable sales growth was driven by 

- [ ] **XOM fiscal 2024**: "Total revenues reached approximately $341 billion, driven by sustained production growth in the Permian Basin and the strategic acquisition of Pioneer Natural Resources."
  - our verdict: **NOT backed** (local model: supported, final: not_found)
  - best filing excerpt: Advantaged Volume Growth – Higher volumes from advantaged projects increased earnings by $3,760 million, as a result of record production in Permian, driven by the Pioneer acquisition and growth in the heritage Permian (2) , and record production in Guyana driven by the Prosperity FPSO start-up.

- [ ] **XOM fiscal 2024**: "Management remains committed to disciplined capital allocation while navigating volatile commodity cycles."
  - our verdict: **NOT backed** (local model: supported, final: not_found)
  - best filing excerpt: While commodity prices depend on supply and demand and may be volatile on a short-term basis, ExxonMobil’s investment decisions are grounded on fundamentals reflected in our long-term business outlook, and use a disciplined approach in selecting and pursuing the most attractive investment opportunit

- [ ] **XOM fiscal 2024**: "Performance was primarily driven by record-level production volumes from the high-margin assets in the Guyana offshore basin and the Permian Basin."
  - our verdict: **NOT backed** (local model: supported, final: not_found)
  - best filing excerpt: Advantaged Volume Growth – Higher volumes from advantaged projects increased earnings by $3,760 million, as a result of record production in Permian, driven by the Pioneer acquisition and growth in the heritage Permian (2) , and record production in Guyana driven by the Prosperity FPSO start-up.

- [ ] **WMT fiscal 2026**: "Despite inflationary headwinds and cautious consumer spending patterns, Walmart’s emphasis on value-driven private label offerings shielded margins, allowing the firm to maintain its competitive pricing edge."
  - our verdict: **NOT backed** (local model: supported, final: not_found)
  - best filing excerpt: Within the categories above, the Sam's Club Member's Mark private label brand offers premium-quality, "Made Without" products across a wide range of categories at competitive, value-driven prices, designed to meet the needs of members. We continue to expand its assortment to reinforce Sam's Club val

- [ ] **XOM fiscal 2024**: "Looking ahead, Exxon remains well-positioned to leverage its upgraded portfolio to maintain competitive returns despite ongoing macroeconomic fluctuations in global commodity pricing."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Specialty Products is well-positioned to help meet growth in lubricants demand through advantaged projects that leverage ExxonMobil's integration, technology, and world-class brands, such as Mobil 1 TM .

- [ ] **AAPL fiscal 2025**: "Additionally, Apple increased its research and development spending to $32.4 billion to fuel long-term innovation."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: (1) Certain instruments defining the rights of holders of long-term debt securities of the Registrant are omitted pursuant to Item 601(b)(4)(iii) of Regulation S-K. The Registrant hereby undertakes to furnish to the SEC, upon request, copies of any such instruments.

- [ ] **WMT fiscal 2025**: "Walmart delivered a robust performance in fiscal 2025, reporting total revenue of $673.8 billion, representing a 5.5% increase that underscores the retailer's enduring dominance in a challenging economic landscape."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Of Walmart International's total net sales, approximately $ 29.5 billion, $ 24.8 billion and $ 20.3 billion related to eCommerce for fiscal 2025, 2024 and 2023, respectively.

- [ ] **PG fiscal 2025**: "Despite facing significant headwinds from unfavorable foreign exchange rates that negatively impacted results by approximately $1.2 billion, the consumer goods giant achieved a robust core earnings per share of $6.91."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Fabric & Home Care net sales were unchanged at $29.6 billion driven by favorable product mix of 1%, offset by unfavorable foreign exchange of 1%. Unit volume was unchanged. Excluding the impact of foreign exchange and acquisitions and divestitures, organic sales increased 2%. Global market share of 

- [ ] **WMT fiscal 2025**: "Driving this momentum, the company saw a 4.2% increase in comparable sales at Walmart U.S., bolstered by significant growth in e-commerce and private brand penetration."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Comparable sales in the U.S., including fuel, increased 4.8% and 4.9% in fiscal 2025 and 2024, respectively, when compared to the previous fiscal year. Walmart U.S. comparable sales increased 4.8% and 5.5% in fiscal 2025 and 2024, respectively. For fiscal 2025, comparable sales growth was driven by 

- [ ] **XOM fiscal 2024**: "Looking ahead, Exxon Mobil remains well-positioned to maintain its competitive edge by prioritizing high-return projects and sustained cash flow generation, ensuring significant value creation for its global investor base."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Exxon Mobil Corporation's divisions and affiliates have many names, including ExxonMobil , Exxon , Esso, Mobil or XTO . For convenience and simplicity, in this report the terms ExxonMobil, Exxon, Esso, Mobil, and XTO , as well as terms like Corporation , Company , our , we, and its , are sometimes u

- [ ] **NFLX fiscal 2024**: "Netflix demonstrated exceptional fiscal 2024 performance, solidifying its dominant position in the global streaming landscape."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: We have audited the accompanying consolidated balance sheets of Netflix, Inc. (the Company) as of December 31, 2024 and 2023, the related consolidated statements of operations, comprehensive income, stockholders’ equity and cash flows for each of the three years in the period ended December 31, 2024

- [ ] **WMT fiscal 2026**: "Walmart delivered a robust performance in fiscal 2026, reporting total revenue of $715 billion and a net income of $22.8 billion."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Of Walmart International's total net sales, approximately $ 35.8 billion, $ 29.5 billion and $ 24.8 billion related to eCommerce for fiscal 2026, 2025 and 2024, respectively.

- [ ] **NFLX fiscal 2025**: "The company reported total annual revenue of $43.2 billion, reflecting a significant expansion in its global subscriber base."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Total U.S. revenues were $ 18.5 billion, $ 16.1 billion and $ 13.8 billion for the years ended December 31, 2025, 2024 and 2023, respectively. See Note 2 Revenue Recognition for additional information about streaming revenue by region.

- [ ] **XOM fiscal 2025**: "This financial success was primarily driven by record production levels in the Permian Basin and strategic optimization of downstream refining assets."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Advantaged Volume Growth – Higher volumes from advantaged assets increased earnings by $3.8 billion, as a result of record production in Permian, driven by the Pioneer acquisition and growth in the heritage Permian (2) , and record production in Guyana driven by the Prosperity FPSO start-up.

- [ ] **PG fiscal 2025**: "Growth was primarily driven by strategic pricing actions that successfully offset elevated commodity costs, alongside a disciplined focus on premiumization within its core fabric and home care segments."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Fabric & Home Care net sales were unchanged at $29.6 billion driven by favorable product mix of 1%, offset by unfavorable foreign exchange of 1%. Unit volume was unchanged. Excluding the impact of foreign exchange and acquisitions and divestitures, organic sales increased 2%. Global market share of 

- [ ] **WMT fiscal 2026**: "Additionally, Walmart successfully managed its inventory levels, ending the year with $58 billion in stock, ensuring optimized product availability across its vast store network."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: • the amount, number, growth, increase, reduction or decrease in or over certain periods, of or in certain financial items or measures or operating measures, including our earnings per share, net sales, growth rates, comparable store and club sales, our eCommerce sales, liabilities, expenses of cert

- [ ] **AAPL fiscal 2025**: "This growth was primarily driven by the strong adoption cycle of the iPhone 16 series, which saw increased demand in international markets."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: The growth in R&D expense during 2025 compared to 2024 was primarily driven by increases in headcount-related expenses and infrastructure-related costs.

- [ ] **XOM fiscal 2025**: "This $2.4 billion gain was primarily driven by the successful integration of the Pioneer Natural Resources acquisition, which significantly bolstered upstream production volumes in the Permian Basin."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Advantaged Volume Growth – Higher volumes from advantaged assets increased earnings by $3.8 billion, as a result of record production in Permian, driven by the Pioneer acquisition and growth in the heritage Permian (2) , and record production in Guyana driven by the Prosperity FPSO start-up.

- [ ] **AAPL fiscal 2026**: "Looking ahead, investors should remain optimistic about the firm's strategic focus on augmented reality hardware and recurring service revenue, which continue to solidify Apple's dominant position within the premium consumer electronics ecosystem despite ongoing global macroeconomic headwinds."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: The Company also offers digital content through subscription-based services, including Apple Arcade ® , a game service; Apple Fitness+ ® , a personalized fitness service; Apple Music ® , which offers users a curated listening experience with on-demand radio stations; Apple News+ ® , a news and magaz

- [ ] **WMT fiscal 2025**: "These results were primarily fueled by strong grocery sales growth and an expanded market share among higher-income households seeking value."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Net sales for the Walmart U.S. segment increased $20.6 billion or 4.7% and $21.3 billion or 5.1% for fiscal 2025 and 2024, respectively, when compared to the previous fiscal year. The increases in net sales were primarily due to increases in comparable sales of 4.8% and 5.5% for fiscal 2025 and 2024

- [ ] **XOM fiscal 2025**: "Furthermore, the successful integration of recent downstream acquisitions expanded refining margins, providing a critical buffer during shifting market cycles."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: While industry refining margins significantly impact Energy Products earnings, strong operational performance, product mix optimization, and disciplined cost control are also critical to strong financial performance.

- [ ] **NFLX fiscal 2025**: "Netflix concluded fiscal 2025 with robust momentum, reporting total revenue of $43.8 billion, a significant 15% increase from the prior year."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Total U.S. revenues were $ 18.5 billion, $ 16.1 billion and $ 13.8 billion for the years ended December 31, 2025, 2024 and 2023, respectively. See Note 2 Revenue Recognition for additional information about streaming revenue by region.

- [ ] **PG fiscal 2026**: "Despite challenging currency headwinds that impacted results by approximately $850 million, P&G maintained its competitive edge, demonstrating the durability of its brand portfolio and operational excellence in consistently delivering value to investors through a volatile fiscal period."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: In the fiscal year ended June 30, 2024, the Company started a limited market portfolio restructuring of its business operations, primarily in certain Enterprise Markets, including Argentina and Nigeria, to address challenging macroeconomic and fiscal conditions. During the period ended September 30,

- [ ] **WMT fiscal 2026**: "Growth was fueled by a 4.2% rise in comparable sales, as value-conscious shoppers increasingly gravitated toward the company's private-label brands during a period of persistent inflationary pressure."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Walmart U.S. comparable sales increased 4.3% and 4.8% in fiscal 2026 and 2025, respectively. Comparable sales in fiscal 2026 were driven by growth in average ticket and transactions, and also reflected growth in unit volumes and strength in all merchandise categories. Comparable sales in fiscal 2025

- [ ] **AAPL fiscal 2026**: "As hardware demand stabilizes, Apple’s ability to monetize its massive installed base remains a key differentiator."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: The Company also offers digital content through subscription-based services, including Apple Arcade ® , a game service; Apple Fitness+ ® , a personalized fitness service; Apple Music ® , which offers users a curated listening experience with on-demand radio stations; Apple News+ ® , a news and magaz

- [ ] **NFLX fiscal 2025**: "As the firm continues to prioritize scale, the balance between subscription revenue and ad-supported growth remains the primary catalyst for long-term shareholder value creation in an increasingly competitive streaming landscape."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: As we scale our streaming service and introduce new features such as our ad-supported subscription plan and live programming, we are developing technology and utilizing third-party “cloud” computing, technology and other services. As we scale our content production, including games, and introduce ne

- [ ] **PG fiscal 2025**: "The company demonstrated significant operational discipline, reflected in a core operating margin expansion of 130 basis points and a robust adjusted free cash flow productivity rate of 95%."
  - our verdict: **NOT backed** (local model: contradicted, final: not_found)
  - best filing excerpt: Adjusted Free Cash Flow Productivity. Adjusted free cash flow productivity is defined as the ratio of adjusted free cash flow to net earnings excluding the non-cash charge for accumulated foreign currency translation losses due to the substantial liquidation of operations in certain Enterprise Marke

- [ ] **NFLX fiscal 2025**: "With a solid balance sheet, the firm is well-positioned to sustain its leadership position in the competitive landscape throughout the remainder of the fiscal year."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: A portion of the outstanding Notes is denominated in foreign currency (comprised of € 4,700 million) and is remeasured into U.S. dollars at each balance sheet date (with remeasurement loss, net of hedging impacts, totaling $ 72 million for the year ended December 31, 2025). See Note 8 Derivative Fin

- [ ] **WMT fiscal 2026**: "Furthermore, increased penetration of high-margin advertising services and membership fees provided a critical tailwind to profitability."
  - our verdict: **NOT backed** (local model: not_found, final: not_found)
  - best filing excerpt: Membership and other income increased 8.7% and 13.3% for fiscal 2026 and 2025, respectively, when compared to the previous fiscal year. For fiscal 2026 and 2025, the increases were primarily due to growth in the membership base and Plus penetration. Fiscal 2026 was also positively impacted by additi

