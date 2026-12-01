# Hand-check sheet: dev.jsonl

For each claim: open the filing link, find the metric for the fiscal year, and tick the
boxes. Two checks per claim:
1. **True value**: does the 'true value' match the filing?
2. **Label**: is the label right? (stated number inside the rounding interval of the
   true value = correct; outside = incorrect)

Write any disagreement under the claim. Count failures at the end.

## dev-PG-029  (clean)

Procter & Gamble reported diluted earnings per share of $5.50 in fiscal 2021. In FY2021, Procter & Gamble recorded operating income of $17.99 billion. In FY2021, Procter & Gamble recorded capital expenditures of $2.79 billion. Procter & Gamble reported net income of $14.3 billion in fiscal year 2021. In fiscal 2021, Procter & Gamble recorded cash flow from operating activities of $18.4 billion.

- **dev-PG-029-c0** `eps_diluted`, Procter & Gamble, fiscal 2021
  - sentence: Procter & Gamble reported diluted earnings per share of $5.50 in fiscal 2021.
  - stated: $5.50 (means 5.50, rounding unit 0.01)
  - true value: 5.5  | concept `EarningsPerShareDiluted`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-029-c1** `operating_income`, Procter & Gamble, fiscal 2021
  - sentence: In FY2021, Procter & Gamble recorded operating income of $17.99 billion.
  - stated: $17.99 billion (means 17990000000.00, rounding unit 10000000)
  - true value: 17986000000  | concept `OperatingIncomeLoss`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-029-c2** `capex`, Procter & Gamble, fiscal 2021
  - sentence: In FY2021, Procter & Gamble recorded capital expenditures of $2.79 billion.
  - stated: $2.79 billion (means 2790000000.00, rounding unit 10000000)
  - true value: 2787000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-029-c3** `net_income`, Procter & Gamble, fiscal 2021
  - sentence: Procter & Gamble reported net income of $14.3 billion in fiscal year 2021.
  - stated: $14.3 billion (means 14300000000.0, rounding unit 100000000)
  - true value: 14306000000  | concept `NetIncomeLoss`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-029-c4** `operating_cash_flow`, Procter & Gamble, fiscal 2021
  - sentence: In fiscal 2021, Procter & Gamble recorded cash flow from operating activities of $18.4 billion.
  - stated: $18.4 billion (means 18400000000.0, rounding unit 100000000)
  - true value: 18371000000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-AAPL-029  (has error)

In fiscal 2024, Apple recorded gross profit of $180,683 million. At the end of fiscal year 2024, Apple reported cash and cash equivalents of $29.9 billion. At the end of FY2024, Apple reported stockholders' equity of $49.44 billion.

- **dev-AAPL-029-c0** `gross_profit`, Apple, fiscal 2024
  - sentence: In fiscal 2024, Apple recorded gross profit of $180,683 million.
  - stated: $180,683 million (means 180683000000, rounding unit 1000000)
  - true value: 180683000000  | concept `GrossProfit`, period ends 2024-09-28
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-029-c1** `cash`, Apple, fiscal 2024
  - sentence: At the end of fiscal year 2024, Apple reported cash and cash equivalents of $29.9 billion.
  - stated: $29.9 billion (means 29900000000.0, rounding unit 100000000)
  - true value: 29943000000  | concept `CashAndCashEquivalentsAtCarryingValue`, period ends 2024-09-28
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-029-c2** `stockholders_equity`, Apple, fiscal 2024
  - sentence: At the end of FY2024, Apple reported stockholders' equity of $49.44 billion.
  - stated: $49.44 billion (means 49440000000.00, rounding unit 10000000)
  - true value: 56950000000  | concept `StockholdersEquity`, period ends 2024-09-28
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **incorrect** (incorrect_number via number_perturb)
  - [ ] true value matches the filing    - [ ] label is right

## dev-AAPL-024  (has error)

At the end of FY2021, Apple reported stockholders' equity of $63,090 million. Apple reported diluted earnings per share of $3.22 in fiscal 2021. At the end of FY2021, Apple reported cash and cash equivalents of $34.9 billion.

- **dev-AAPL-024-c0** `stockholders_equity`, Apple, fiscal 2021
  - sentence: At the end of FY2021, Apple reported stockholders' equity of $63,090 million.
  - stated: $63,090 million (means 63090000000, rounding unit 1000000)
  - true value: 63090000000  | concept `StockholdersEquity`, period ends 2021-09-25
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-024-c1** `eps_diluted`, Apple, fiscal 2021
  - sentence: Apple reported diluted earnings per share of $3.22 in fiscal 2021.
  - stated: $3.22 (means 3.22, rounding unit 0.01)
  - true value: 5.61  | concept `EarningsPerShareDiluted`, period ends 2021-09-25
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/
  - generator label: **incorrect** (incorrect_number via number_perturb)
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-024-c2** `cash`, Apple, fiscal 2021
  - sentence: At the end of FY2021, Apple reported cash and cash equivalents of $34.9 billion.
  - stated: $34.9 billion (means 34900000000.0, rounding unit 100000000)
  - true value: 34940000000  | concept `CashAndCashEquivalentsAtCarryingValue`, period ends 2021-09-25
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019322000108/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-PG-025  (has error)

At the end of fiscal 2021, Procter & Gamble reported total assets of $119.31 billion. Procter & Gamble reported cash flow from operating activities of $18,371 million in fiscal 2021. In FY2021, Procter & Gamble recorded capital expenditures of $2.79 billion. In FY2021, Procter & Gamble recorded net income of $14,306 million. In fiscal 2021, Procter & Gamble recorded revenue of $29.70 billion.

- **dev-PG-025-c0** `total_assets`, Procter & Gamble, fiscal 2021
  - sentence: At the end of fiscal 2021, Procter & Gamble reported total assets of $119.31 billion.
  - stated: $119.31 billion (means 119310000000.00, rounding unit 10000000)
  - true value: 119307000000  | concept `Assets`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-025-c1** `operating_cash_flow`, Procter & Gamble, fiscal 2021
  - sentence: Procter & Gamble reported cash flow from operating activities of $18,371 million in fiscal 2021.
  - stated: $18,371 million (means 18371000000, rounding unit 1000000)
  - true value: 18371000000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-025-c2** `capex`, Procter & Gamble, fiscal 2021
  - sentence: In FY2021, Procter & Gamble recorded capital expenditures of $2.79 billion.
  - stated: $2.79 billion (means 2790000000.00, rounding unit 10000000)
  - true value: 2787000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-025-c3** `net_income`, Procter & Gamble, fiscal 2021
  - sentence: In FY2021, Procter & Gamble recorded net income of $14,306 million.
  - stated: $14,306 million (means 14306000000, rounding unit 1000000)
  - true value: 14306000000  | concept `NetIncomeLoss`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-025-c4** `revenue`, Procter & Gamble, fiscal 2021
  - sentence: In fiscal 2021, Procter & Gamble recorded revenue of $29.70 billion.
  - stated: $29.70 billion (means 29700000000.00, rounding unit 10000000)
  - true value: 76118000000  | concept `Revenues`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **incorrect** (misattribution via entity_swap), number really from: Netflix
  - [ ] true value matches the filing    - [ ] label is right

## dev-NFLX-013  (has error)

Netflix reported capital expenditures of $16,857 million in FY2023. For fiscal 2023, Netflix's cash flow from operating activities came to $7,274 million. Netflix reported operating income of $7.0 billion in fiscal year 2023.

- **dev-NFLX-013-c0** `capex`, Netflix, fiscal 2023
  - sentence: Netflix reported capital expenditures of $16,857 million in FY2023.
  - stated: $16,857 million (means 16857000000, rounding unit 1000000)
  - true value: 348552000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/
  - generator label: **incorrect** (misattribution via entity_swap), number really from: Walmart
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-013-c1** `operating_cash_flow`, Netflix, fiscal 2023
  - sentence: For fiscal 2023, Netflix's cash flow from operating activities came to $7,274 million.
  - stated: $7,274 million (means 7274000000, rounding unit 1000000)
  - true value: 7274301000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-013-c2** `operating_income`, Netflix, fiscal 2023
  - sentence: Netflix reported operating income of $7.0 billion in fiscal year 2023.
  - stated: $7.0 billion (means 7000000000.0, rounding unit 100000000)
  - true value: 6954003000  | concept `OperatingIncomeLoss`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-WMT-019  (has error)

Walmart reported net income of $13.7 billion in fiscal 2022. Walmart reported operating income of $25,942 million in fiscal 2022. As of the fiscal year 2022 year end, Walmart's total assets came to $170.15 billion. Walmart reported capital expenditures of $13.11 billion in FY2022.

- **dev-WMT-019-c0** `net_income`, Walmart, fiscal 2022
  - sentence: Walmart reported net income of $13.7 billion in fiscal 2022.
  - stated: $13.7 billion (means 13700000000.0, rounding unit 100000000)
  - true value: 13673000000  | concept `NetIncomeLoss`, period ends 2022-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416924000056/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-019-c1** `operating_income`, Walmart, fiscal 2022
  - sentence: Walmart reported operating income of $25,942 million in fiscal 2022.
  - stated: $25,942 million (means 25942000000, rounding unit 1000000)
  - true value: 25942000000  | concept `OperatingIncomeLoss`, period ends 2022-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416924000056/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-019-c2** `total_assets`, Walmart, fiscal 2022
  - sentence: As of the fiscal year 2022 year end, Walmart's total assets came to $170.15 billion.
  - stated: $170.15 billion (means 170150000000.00, rounding unit 10000000)
  - true value: 244860000000  | concept `Assets`, period ends 2022-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416924000056/
  - generator label: **incorrect** (incorrect_number via number_perturb)
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-019-c3** `capex`, Walmart, fiscal 2022
  - sentence: Walmart reported capital expenditures of $13.11 billion in FY2022.
  - stated: $13.11 billion (means 13110000000.00, rounding unit 10000000)
  - true value: 13106000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2022-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416924000056/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-NFLX-033  (clean)

At the end of fiscal year 2022, Netflix reported total assets of $48,595 million. In fiscal year 2022, Netflix recorded cash flow from operating activities of $2.0 billion. For fiscal year 2022, Netflix's net income came to $4,492 million.

- **dev-NFLX-033-c0** `total_assets`, Netflix, fiscal 2022
  - sentence: At the end of fiscal year 2022, Netflix reported total assets of $48,595 million.
  - stated: $48,595 million (means 48595000000, rounding unit 1000000)
  - true value: 48594768000  | concept `Assets`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528024000030/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-033-c1** `operating_cash_flow`, Netflix, fiscal 2022
  - sentence: In fiscal year 2022, Netflix recorded cash flow from operating activities of $2.0 billion.
  - stated: $2.0 billion (means 2000000000.0, rounding unit 100000000)
  - true value: 2026257000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528025000044/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-033-c2** `net_income`, Netflix, fiscal 2022
  - sentence: For fiscal year 2022, Netflix's net income came to $4,492 million.
  - stated: $4,492 million (means 4492000000, rounding unit 1000000)
  - true value: 4491924000  | concept `NetIncomeLoss`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528025000044/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-XOM-027  (clean)

At the end of fiscal 2024, Exxon Mobil reported stockholders' equity of $263,705 million. For FY2024, Exxon Mobil's cash flow from operating activities came to $55.0 billion. For FY2024, Exxon Mobil's capital expenditures came to $24.3 billion. As of the fiscal year 2024 year end, Exxon Mobil's total assets came to $453.48 billion.

- **dev-XOM-027-c0** `stockholders_equity`, Exxon Mobil, fiscal 2024
  - sentence: At the end of fiscal 2024, Exxon Mobil reported stockholders' equity of $263,705 million.
  - stated: $263,705 million (means 263705000000, rounding unit 1000000)
  - true value: 263705000000  | concept `StockholdersEquity`, period ends 2024-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-027-c1** `operating_cash_flow`, Exxon Mobil, fiscal 2024
  - sentence: For FY2024, Exxon Mobil's cash flow from operating activities came to $55.0 billion.
  - stated: $55.0 billion (means 55000000000.0, rounding unit 100000000)
  - true value: 55022000000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2024-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-027-c2** `capex`, Exxon Mobil, fiscal 2024
  - sentence: For FY2024, Exxon Mobil's capital expenditures came to $24.3 billion.
  - stated: $24.3 billion (means 24300000000.0, rounding unit 100000000)
  - true value: 24306000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2024-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-027-c3** `total_assets`, Exxon Mobil, fiscal 2024
  - sentence: As of the fiscal year 2024 year end, Exxon Mobil's total assets came to $453.48 billion.
  - stated: $453.48 billion (means 453480000000.00, rounding unit 10000000)
  - true value: 453475000000  | concept `Assets`, period ends 2024-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-AAPL-019  (clean)

In FY2022, Apple recorded capital expenditures of $10.7 billion. At the end of FY2022, Apple reported total assets of $352.76 billion. For fiscal year 2022, Apple's cash flow from operating activities came to $122.15 billion. Apple reported net income of $99.80 billion in FY2022. At the end of fiscal year 2022, Apple reported stockholders' equity of $50.7 billion.

- **dev-AAPL-019-c0** `capex`, Apple, fiscal 2022
  - sentence: In FY2022, Apple recorded capital expenditures of $10.7 billion.
  - stated: $10.7 billion (means 10700000000.0, rounding unit 100000000)
  - true value: 10708000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-019-c1** `total_assets`, Apple, fiscal 2022
  - sentence: At the end of FY2022, Apple reported total assets of $352.76 billion.
  - stated: $352.76 billion (means 352760000000.00, rounding unit 10000000)
  - true value: 352755000000  | concept `Assets`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-019-c2** `operating_cash_flow`, Apple, fiscal 2022
  - sentence: For fiscal year 2022, Apple's cash flow from operating activities came to $122.15 billion.
  - stated: $122.15 billion (means 122150000000.00, rounding unit 10000000)
  - true value: 122151000000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-019-c3** `net_income`, Apple, fiscal 2022
  - sentence: Apple reported net income of $99.80 billion in FY2022.
  - stated: $99.80 billion (means 99800000000.00, rounding unit 10000000)
  - true value: 99803000000  | concept `NetIncomeLoss`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-019-c4** `stockholders_equity`, Apple, fiscal 2022
  - sentence: At the end of fiscal year 2022, Apple reported stockholders' equity of $50.7 billion.
  - stated: $50.7 billion (means 50700000000.0, rounding unit 100000000)
  - true value: 50672000000  | concept `StockholdersEquity`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-AAPL-035  (has error)

Apple reported revenue of $383.3 billion in FY2023. Apple reported diluted earnings per share of $6.11 in fiscal 2023. At the end of FY2023, Apple reported stockholders' equity of $56,950 million. In fiscal 2023, Apple recorded net income of $97.00 billion.

- **dev-AAPL-035-c0** `revenue`, Apple, fiscal 2023
  - sentence: Apple reported revenue of $383.3 billion in FY2023.
  - stated: $383.3 billion (means 383300000000.0, rounding unit 100000000)
  - true value: 383285000000  | concept `RevenueFromContractWithCustomerExcludingAssessedTax`, period ends 2023-09-30
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-035-c1** `eps_diluted`, Apple, fiscal 2023
  - sentence: Apple reported diluted earnings per share of $6.11 in fiscal 2023.
  - stated: $6.11 (means 6.11, rounding unit 0.01)
  - true value: 6.13  | concept `EarningsPerShareDiluted`, period ends 2023-09-30
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/
  - generator label: **incorrect** (temporal_error via period_shift), number really from: fiscal 2022
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-035-c2** `stockholders_equity`, Apple, fiscal 2023
  - sentence: At the end of FY2023, Apple reported stockholders' equity of $56,950 million.
  - stated: $56,950 million (means 56950000000, rounding unit 1000000)
  - true value: 62146000000  | concept `StockholdersEquity`, period ends 2023-09-30
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **incorrect** (temporal_error via period_shift), number really from: fiscal 2024
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-035-c3** `net_income`, Apple, fiscal 2023
  - sentence: In fiscal 2023, Apple recorded net income of $97.00 billion.
  - stated: $97.00 billion (means 97000000000.00, rounding unit 10000000)
  - true value: 96995000000  | concept `NetIncomeLoss`, period ends 2023-09-30
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-AAPL-000  (clean)

As of the FY2025 year end, Apple's total assets came to $359.24 billion. For FY2025, Apple's gross profit came to $195,201 million. In FY2025, Apple recorded capital expenditures of $12.7 billion.

- **dev-AAPL-000-c0** `total_assets`, Apple, fiscal 2025
  - sentence: As of the FY2025 year end, Apple's total assets came to $359.24 billion.
  - stated: $359.24 billion (means 359240000000.00, rounding unit 10000000)
  - true value: 359241000000  | concept `Assets`, period ends 2025-09-27
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-000-c1** `gross_profit`, Apple, fiscal 2025
  - sentence: For FY2025, Apple's gross profit came to $195,201 million.
  - stated: $195,201 million (means 195201000000, rounding unit 1000000)
  - true value: 195201000000  | concept `GrossProfit`, period ends 2025-09-27
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-000-c2** `capex`, Apple, fiscal 2025
  - sentence: In FY2025, Apple recorded capital expenditures of $12.7 billion.
  - stated: $12.7 billion (means 12700000000.0, rounding unit 100000000)
  - true value: 12715000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2025-09-27
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-NFLX-018  (clean)

For fiscal 2021, Netflix's revenue came to $29,698 million. Netflix reported diluted earnings per share of $11.24 in FY2021. As of the FY2021 year end, Netflix's total assets came to $44,585 million.

- **dev-NFLX-018-c0** `revenue`, Netflix, fiscal 2021
  - sentence: For fiscal 2021, Netflix's revenue came to $29,698 million.
  - stated: $29,698 million (means 29698000000, rounding unit 1000000)
  - true value: 29697844000  | concept `Revenues`, period ends 2021-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528024000030/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-018-c1** `eps_diluted`, Netflix, fiscal 2021
  - sentence: Netflix reported diluted earnings per share of $11.24 in FY2021.
  - stated: $11.24 (means 11.24, rounding unit 0.01)
  - true value: 11.24  | concept `EarningsPerShareDiluted`, period ends 2021-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528024000030/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-018-c2** `total_assets`, Netflix, fiscal 2021
  - sentence: As of the FY2021 year end, Netflix's total assets came to $44,585 million.
  - stated: $44,585 million (means 44585000000, rounding unit 1000000)
  - true value: 44584663000  | concept `Assets`, period ends 2021-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528023000035/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-XOM-016  (has error)

Exxon Mobil reported capital expenditures of $18.41 billion in FY2022. At the end of fiscal 2022, Exxon Mobil reported stockholders' equity of $83.3 billion. As of the fiscal 2022 year end, Exxon Mobil's total assets came to $369,067 million.

- **dev-XOM-016-c0** `capex`, Exxon Mobil, fiscal 2022
  - sentence: Exxon Mobil reported capital expenditures of $18.41 billion in FY2022.
  - stated: $18.41 billion (means 18410000000.00, rounding unit 10000000)
  - true value: 18407000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408825000010/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-016-c1** `stockholders_equity`, Exxon Mobil, fiscal 2022
  - sentence: At the end of fiscal 2022, Exxon Mobil reported stockholders' equity of $83.3 billion.
  - stated: $83.3 billion (means 83300000000.0, rounding unit 100000000)
  - true value: 195049000000  | concept `StockholdersEquity`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408824000018/
  - generator label: **incorrect** (misattribution via entity_swap), number really from: Walmart
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-016-c2** `total_assets`, Exxon Mobil, fiscal 2022
  - sentence: As of the fiscal 2022 year end, Exxon Mobil's total assets came to $369,067 million.
  - stated: $369,067 million (means 369067000000, rounding unit 1000000)
  - true value: 369067000000  | concept `Assets`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408825000010/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-XOM-026  (has error)

At the end of fiscal year 2020, Exxon Mobil reported stockholders' equity of $157 million. As of the fiscal year 2020 year end, Exxon Mobil's cash and cash equivalents came to $4.4 billion. Exxon Mobil reported capital expenditures of $17.3 billion in fiscal 2020.

- **dev-XOM-026-c0** `stockholders_equity`, Exxon Mobil, fiscal 2020
  - sentence: At the end of fiscal year 2020, Exxon Mobil reported stockholders' equity of $157 million.
  - stated: $157 million (means 157000000, rounding unit 1000000)
  - true value: 157150000000  | concept `StockholdersEquity`, period ends 2020-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408822000011/
  - generator label: **incorrect** (incorrect_number via scale_error)
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-026-c1** `cash`, Exxon Mobil, fiscal 2020
  - sentence: As of the fiscal year 2020 year end, Exxon Mobil's cash and cash equivalents came to $4.4 billion.
  - stated: $4.4 billion (means 4400000000.0, rounding unit 100000000)
  - true value: 4364000000  | concept `CashAndCashEquivalentsAtCarryingValue`, period ends 2020-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408822000011/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-026-c2** `capex`, Exxon Mobil, fiscal 2020
  - sentence: Exxon Mobil reported capital expenditures of $17.3 billion in fiscal 2020.
  - stated: $17.3 billion (means 17300000000.0, rounding unit 100000000)
  - true value: 17282000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2020-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408823000020/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-PG-005  (has error)

Procter & Gamble reported net income of $14.3 billion in FY2021. Procter & Gamble reported cash flow from operating activities of $18.4 billion in fiscal year 2021. Procter & Gamble reported revenue of $365.8 billion in fiscal 2021. For fiscal 2021, Procter & Gamble's diluted earnings per share came to $5.50.

- **dev-PG-005-c0** `net_income`, Procter & Gamble, fiscal 2021
  - sentence: Procter & Gamble reported net income of $14.3 billion in FY2021.
  - stated: $14.3 billion (means 14300000000.0, rounding unit 100000000)
  - true value: 14306000000  | concept `NetIncomeLoss`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-005-c1** `operating_cash_flow`, Procter & Gamble, fiscal 2021
  - sentence: Procter & Gamble reported cash flow from operating activities of $18.4 billion in fiscal year 2021.
  - stated: $18.4 billion (means 18400000000.0, rounding unit 100000000)
  - true value: 18371000000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-005-c2** `revenue`, Procter & Gamble, fiscal 2021
  - sentence: Procter & Gamble reported revenue of $365.8 billion in fiscal 2021.
  - stated: $365.8 billion (means 365800000000.0, rounding unit 100000000)
  - true value: 76118000000  | concept `Revenues`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **incorrect** (misattribution via entity_swap), number really from: Apple
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-005-c3** `eps_diluted`, Procter & Gamble, fiscal 2021
  - sentence: For fiscal 2021, Procter & Gamble's diluted earnings per share came to $5.50.
  - stated: $5.50 (means 5.50, rounding unit 0.01)
  - true value: 5.5  | concept `EarningsPerShareDiluted`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-NFLX-029  (clean)

In FY2025, Netflix recorded cash flow from operating activities of $10.1 billion. As of the fiscal year 2025 year end, Netflix's cash and cash equivalents came to $9.03 billion. Netflix reported operating income of $13.3 billion in fiscal year 2025. Netflix reported revenue of $45.18 billion in FY2025.

- **dev-NFLX-029-c0** `operating_cash_flow`, Netflix, fiscal 2025
  - sentence: In FY2025, Netflix recorded cash flow from operating activities of $10.1 billion.
  - stated: $10.1 billion (means 10100000000.0, rounding unit 100000000)
  - true value: 10149273000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2025-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-029-c1** `cash`, Netflix, fiscal 2025
  - sentence: As of the fiscal year 2025 year end, Netflix's cash and cash equivalents came to $9.03 billion.
  - stated: $9.03 billion (means 9030000000.00, rounding unit 10000000)
  - true value: 9033681000  | concept `CashAndCashEquivalentsAtCarryingValue`, period ends 2025-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-029-c2** `operating_income`, Netflix, fiscal 2025
  - sentence: Netflix reported operating income of $13.3 billion in fiscal year 2025.
  - stated: $13.3 billion (means 13300000000.0, rounding unit 100000000)
  - true value: 13326603000  | concept `OperatingIncomeLoss`, period ends 2025-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-029-c3** `revenue`, Netflix, fiscal 2025
  - sentence: Netflix reported revenue of $45.18 billion in FY2025.
  - stated: $45.18 billion (means 45180000000.00, rounding unit 10000000)
  - true value: 45183036000  | concept `Revenues`, period ends 2025-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-WMT-032  (clean)

For fiscal year 2025, Walmart's cash flow from operating activities came to $36.44 billion. At the end of fiscal year 2025, Walmart reported stockholders' equity of $91,013 million. As of the FY2025 year end, Walmart's total equity came to $97.42 billion. For FY2025, Walmart's operating income came to $29,348 million. For fiscal year 2025, Walmart's net income came to $19,436 million.

- **dev-WMT-032-c0** `operating_cash_flow`, Walmart, fiscal 2025
  - sentence: For fiscal year 2025, Walmart's cash flow from operating activities came to $36.44 billion.
  - stated: $36.44 billion (means 36440000000.00, rounding unit 10000000)
  - true value: 36443000000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2025-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-032-c1** `stockholders_equity`, Walmart, fiscal 2025
  - sentence: At the end of fiscal year 2025, Walmart reported stockholders' equity of $91,013 million.
  - stated: $91,013 million (means 91013000000, rounding unit 1000000)
  - true value: 91013000000  | concept `StockholdersEquity`, period ends 2025-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-032-c2** `total_equity`, Walmart, fiscal 2025
  - sentence: As of the FY2025 year end, Walmart's total equity came to $97.42 billion.
  - stated: $97.42 billion (means 97420000000.00, rounding unit 10000000)
  - true value: 97421000000  | concept `StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest`, period ends 2025-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-032-c3** `operating_income`, Walmart, fiscal 2025
  - sentence: For FY2025, Walmart's operating income came to $29,348 million.
  - stated: $29,348 million (means 29348000000, rounding unit 1000000)
  - true value: 29348000000  | concept `OperatingIncomeLoss`, period ends 2025-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-032-c4** `net_income`, Walmart, fiscal 2025
  - sentence: For fiscal year 2025, Walmart's net income came to $19,436 million.
  - stated: $19,436 million (means 19436000000, rounding unit 1000000)
  - true value: 19436000000  | concept `NetIncomeLoss`, period ends 2025-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-WMT-020  (has error)

At the end of fiscal year 2025, Walmart reported stockholders' equity of $91.0 billion. As of the FY2025 year end, Walmart's total equity came to $97.42 billion. For FY2025, Walmart's capital expenditures came to $14.6 billion. For FY2025, Walmart's diluted earnings per share came to $2.41.

- **dev-WMT-020-c0** `stockholders_equity`, Walmart, fiscal 2025
  - sentence: At the end of fiscal year 2025, Walmart reported stockholders' equity of $91.0 billion.
  - stated: $91.0 billion (means 91000000000.0, rounding unit 100000000)
  - true value: 91013000000  | concept `StockholdersEquity`, period ends 2025-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-020-c1** `total_equity`, Walmart, fiscal 2025
  - sentence: As of the FY2025 year end, Walmart's total equity came to $97.42 billion.
  - stated: $97.42 billion (means 97420000000.00, rounding unit 10000000)
  - true value: 97421000000  | concept `StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest`, period ends 2025-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-020-c2** `capex`, Walmart, fiscal 2025
  - sentence: For FY2025, Walmart's capital expenditures came to $14.6 billion.
  - stated: $14.6 billion (means 14600000000.0, rounding unit 100000000)
  - true value: 23783000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2025-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **incorrect** (incorrect_number via number_perturb)
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-020-c3** `eps_diluted`, Walmart, fiscal 2025
  - sentence: For FY2025, Walmart's diluted earnings per share came to $2.41.
  - stated: $2.41 (means 2.41, rounding unit 0.01)
  - true value: 2.41  | concept `EarningsPerShareDiluted`, period ends 2025-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-PG-000  (has error)

Procter & Gamble reported capital expenditures of $3,773 million in fiscal year 2026. At the end of fiscal year 2026, Procter & Gamble reported total equity of $54.31 billion. For fiscal year 2026, Procter & Gamble's net income came to $16.05 billion. As of the fiscal year 2026 year end, Procter & Gamble's total assets came to $126.5 billion.

- **dev-PG-000-c0** `capex`, Procter & Gamble, fiscal 2026
  - sentence: Procter & Gamble reported capital expenditures of $3,773 million in fiscal year 2026.
  - stated: $3,773 million (means 3773000000, rounding unit 1000000)
  - true value: 4409000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2026-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042426000103/
  - generator label: **incorrect** (temporal_error via period_shift), number really from: fiscal 2025
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-000-c1** `total_equity`, Procter & Gamble, fiscal 2026
  - sentence: At the end of fiscal year 2026, Procter & Gamble reported total equity of $54.31 billion.
  - stated: $54.31 billion (means 54310000000.00, rounding unit 10000000)
  - true value: 54311000000  | concept `StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest`, period ends 2026-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042426000103/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-000-c2** `net_income`, Procter & Gamble, fiscal 2026
  - sentence: For fiscal year 2026, Procter & Gamble's net income came to $16.05 billion.
  - stated: $16.05 billion (means 16050000000.00, rounding unit 10000000)
  - true value: 16046000000  | concept `NetIncomeLoss`, period ends 2026-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042426000103/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-000-c3** `total_assets`, Procter & Gamble, fiscal 2026
  - sentence: As of the fiscal year 2026 year end, Procter & Gamble's total assets came to $126.5 billion.
  - stated: $126.5 billion (means 126500000000.0, rounding unit 100000000)
  - true value: 126521000000  | concept `Assets`, period ends 2026-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042426000103/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-PG-032  (clean)

As of the fiscal year 2021 year end, Procter & Gamble's total assets came to $119.3 billion. Procter & Gamble reported net income of $14,306 million in FY2021. For fiscal 2021, Procter & Gamble's diluted earnings per share came to $5.50.

- **dev-PG-032-c0** `total_assets`, Procter & Gamble, fiscal 2021
  - sentence: As of the fiscal year 2021 year end, Procter & Gamble's total assets came to $119.3 billion.
  - stated: $119.3 billion (means 119300000000.0, rounding unit 100000000)
  - true value: 119307000000  | concept `Assets`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-032-c1** `net_income`, Procter & Gamble, fiscal 2021
  - sentence: Procter & Gamble reported net income of $14,306 million in FY2021.
  - stated: $14,306 million (means 14306000000, rounding unit 1000000)
  - true value: 14306000000  | concept `NetIncomeLoss`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-032-c2** `eps_diluted`, Procter & Gamble, fiscal 2021
  - sentence: For fiscal 2021, Procter & Gamble's diluted earnings per share came to $5.50.
  - stated: $5.50 (means 5.50, rounding unit 0.01)
  - true value: 5.5  | concept `EarningsPerShareDiluted`, period ends 2021-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042423000073/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-XOM-015  (clean)

As of the FY2023 year end, Exxon Mobil's total assets came to $376.3 billion. For FY2023, Exxon Mobil's diluted earnings per share came to $8.89. At the end of fiscal year 2023, Exxon Mobil reported stockholders' equity of $204.80 billion.

- **dev-XOM-015-c0** `total_assets`, Exxon Mobil, fiscal 2023
  - sentence: As of the FY2023 year end, Exxon Mobil's total assets came to $376.3 billion.
  - stated: $376.3 billion (means 376300000000.0, rounding unit 100000000)
  - true value: 376317000000  | concept `Assets`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408825000010/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-015-c1** `eps_diluted`, Exxon Mobil, fiscal 2023
  - sentence: For FY2023, Exxon Mobil's diluted earnings per share came to $8.89.
  - stated: $8.89 (means 8.89, rounding unit 0.01)
  - true value: 8.89  | concept `EarningsPerShareDiluted`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-015-c2** `stockholders_equity`, Exxon Mobil, fiscal 2023
  - sentence: At the end of fiscal year 2023, Exxon Mobil reported stockholders' equity of $204.80 billion.
  - stated: $204.80 billion (means 204800000000.00, rounding unit 10000000)
  - true value: 204802000000  | concept `StockholdersEquity`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408825000010/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-AAPL-012  (has error)

In FY2024, Apple recorded capital expenditures of $12.72 billion. For fiscal 2024, Apple's operating income came to $123,216 million. As of the fiscal 2024 year end, Apple's total assets came to $365.0 billion. For fiscal year 2024, Apple's net income came to $93.7 billion. For FY2024, Apple's revenue came to $349,585 million.

- **dev-AAPL-012-c0** `capex`, Apple, fiscal 2024
  - sentence: In FY2024, Apple recorded capital expenditures of $12.72 billion.
  - stated: $12.72 billion (means 12720000000.00, rounding unit 10000000)
  - true value: 9447000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2024-09-28
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **incorrect** (temporal_error via period_shift), number really from: fiscal 2025
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-012-c1** `operating_income`, Apple, fiscal 2024
  - sentence: For fiscal 2024, Apple's operating income came to $123,216 million.
  - stated: $123,216 million (means 123216000000, rounding unit 1000000)
  - true value: 123216000000  | concept `OperatingIncomeLoss`, period ends 2024-09-28
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-012-c2** `total_assets`, Apple, fiscal 2024
  - sentence: As of the fiscal 2024 year end, Apple's total assets came to $365.0 billion.
  - stated: $365.0 billion (means 365000000000.0, rounding unit 100000000)
  - true value: 364980000000  | concept `Assets`, period ends 2024-09-28
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-012-c3** `net_income`, Apple, fiscal 2024
  - sentence: For fiscal year 2024, Apple's net income came to $93.7 billion.
  - stated: $93.7 billion (means 93700000000.0, rounding unit 100000000)
  - true value: 93736000000  | concept `NetIncomeLoss`, period ends 2024-09-28
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-012-c4** `revenue`, Apple, fiscal 2024
  - sentence: For FY2024, Apple's revenue came to $349,585 million.
  - stated: $349,585 million (means 349585000000, rounding unit 1000000)
  - true value: 391035000000  | concept `RevenueFromContractWithCustomerExcludingAssessedTax`, period ends 2024-09-28
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **incorrect** (misattribution via entity_swap), number really from: Exxon Mobil
  - [ ] true value matches the filing    - [ ] label is right

## dev-WMT-035  (has error)

For fiscal year 2024, Walmart's diluted earnings per share came to $0.96. Walmart reported cash flow from operating activities of $35.73 billion in fiscal 2024. At the end of fiscal 2024, Walmart reported total assets of $252.4 billion.

- **dev-WMT-035-c0** `eps_diluted`, Walmart, fiscal 2024
  - sentence: For fiscal year 2024, Walmart's diluted earnings per share came to $0.96.
  - stated: $0.96 (means 0.96, rounding unit 0.01)
  - true value: 1.91  | concept `EarningsPerShareDiluted`, period ends 2024-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **incorrect** (incorrect_number via number_perturb)
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-035-c1** `operating_cash_flow`, Walmart, fiscal 2024
  - sentence: Walmart reported cash flow from operating activities of $35.73 billion in fiscal 2024.
  - stated: $35.73 billion (means 35730000000.00, rounding unit 10000000)
  - true value: 35726000000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2024-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-035-c2** `total_assets`, Walmart, fiscal 2024
  - sentence: At the end of fiscal 2024, Walmart reported total assets of $252.4 billion.
  - stated: $252.4 billion (means 252400000000.0, rounding unit 100000000)
  - true value: 252399000000  | concept `Assets`, period ends 2024-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-WMT-034  (clean)

At the end of fiscal year 2026, Walmart reported total equity of $105,887 million. In fiscal year 2026, Walmart recorded diluted earnings per share of $2.73. At the end of FY2026, Walmart reported stockholders' equity of $99,617 million. Walmart reported net income of $21.89 billion in fiscal 2026.

- **dev-WMT-034-c0** `total_equity`, Walmart, fiscal 2026
  - sentence: At the end of fiscal year 2026, Walmart reported total equity of $105,887 million.
  - stated: $105,887 million (means 105887000000, rounding unit 1000000)
  - true value: 105887000000  | concept `StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest`, period ends 2026-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-034-c1** `eps_diluted`, Walmart, fiscal 2026
  - sentence: In fiscal year 2026, Walmart recorded diluted earnings per share of $2.73.
  - stated: $2.73 (means 2.73, rounding unit 0.01)
  - true value: 2.73  | concept `EarningsPerShareDiluted`, period ends 2026-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-034-c2** `stockholders_equity`, Walmart, fiscal 2026
  - sentence: At the end of FY2026, Walmart reported stockholders' equity of $99,617 million.
  - stated: $99,617 million (means 99617000000, rounding unit 1000000)
  - true value: 99617000000  | concept `StockholdersEquity`, period ends 2026-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-WMT-034-c3** `net_income`, Walmart, fiscal 2026
  - sentence: Walmart reported net income of $21.89 billion in fiscal 2026.
  - stated: $21.89 billion (means 21890000000.00, rounding unit 10000000)
  - true value: 21893000000  | concept `NetIncomeLoss`, period ends 2026-01-31
  - filing: https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-PG-003  (has error)

In FY2025, Procter & Gamble recorded capital expenditures of $3,773.0 billion. Procter & Gamble reported operating income of $20.5 billion in FY2025. For FY2025, Procter & Gamble's net income came to $16.0 billion.

- **dev-PG-003-c0** `capex`, Procter & Gamble, fiscal 2025
  - sentence: In FY2025, Procter & Gamble recorded capital expenditures of $3,773.0 billion.
  - stated: $3,773.0 billion (means 3773000000000.0, rounding unit 100000000)
  - true value: 3773000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2025-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042426000103/
  - generator label: **incorrect** (incorrect_number via scale_error)
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-003-c1** `operating_income`, Procter & Gamble, fiscal 2025
  - sentence: Procter & Gamble reported operating income of $20.5 billion in FY2025.
  - stated: $20.5 billion (means 20500000000.0, rounding unit 100000000)
  - true value: 20451000000  | concept `OperatingIncomeLoss`, period ends 2025-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042426000103/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-PG-003-c2** `net_income`, Procter & Gamble, fiscal 2025
  - sentence: For FY2025, Procter & Gamble's net income came to $16.0 billion.
  - stated: $16.0 billion (means 16000000000.0, rounding unit 100000000)
  - true value: 15974000000  | concept `NetIncomeLoss`, period ends 2025-06-30
  - filing: https://www.sec.gov/Archives/edgar/data/80424/000008042426000103/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-XOM-038  (clean)

As of the fiscal year 2023 year end, Exxon Mobil's cash and cash equivalents came to $31,539 million. In fiscal year 2023, Exxon Mobil recorded cash flow from operating activities of $55,369 million. At the end of fiscal year 2023, Exxon Mobil reported stockholders' equity of $204.8 billion. Exxon Mobil reported revenue of $344.58 billion in fiscal year 2023.

- **dev-XOM-038-c0** `cash`, Exxon Mobil, fiscal 2023
  - sentence: As of the fiscal year 2023 year end, Exxon Mobil's cash and cash equivalents came to $31,539 million.
  - stated: $31,539 million (means 31539000000, rounding unit 1000000)
  - true value: 31539000000  | concept `CashAndCashEquivalentsAtCarryingValue`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408825000010/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-038-c1** `operating_cash_flow`, Exxon Mobil, fiscal 2023
  - sentence: In fiscal year 2023, Exxon Mobil recorded cash flow from operating activities of $55,369 million.
  - stated: $55,369 million (means 55369000000, rounding unit 1000000)
  - true value: 55369000000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-038-c2** `stockholders_equity`, Exxon Mobil, fiscal 2023
  - sentence: At the end of fiscal year 2023, Exxon Mobil reported stockholders' equity of $204.8 billion.
  - stated: $204.8 billion (means 204800000000.0, rounding unit 100000000)
  - true value: 204802000000  | concept `StockholdersEquity`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408825000010/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-XOM-038-c3** `revenue`, Exxon Mobil, fiscal 2023
  - sentence: Exxon Mobil reported revenue of $344.58 billion in fiscal year 2023.
  - stated: $344.58 billion (means 344580000000.00, rounding unit 10000000)
  - true value: 344582000000  | concept `Revenues`, period ends 2023-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-NFLX-027  (clean)

In FY2022, Netflix recorded operating income of $5,633 million. At the end of fiscal year 2022, Netflix reported total assets of $48.59 billion. Netflix reported capital expenditures of $408 million in fiscal 2022.

- **dev-NFLX-027-c0** `operating_income`, Netflix, fiscal 2022
  - sentence: In FY2022, Netflix recorded operating income of $5,633 million.
  - stated: $5,633 million (means 5633000000, rounding unit 1000000)
  - true value: 5632831000  | concept `OperatingIncomeLoss`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528025000044/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-027-c1** `total_assets`, Netflix, fiscal 2022
  - sentence: At the end of fiscal year 2022, Netflix reported total assets of $48.59 billion.
  - stated: $48.59 billion (means 48590000000.00, rounding unit 10000000)
  - true value: 48594768000  | concept `Assets`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528024000030/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-027-c2** `capex`, Netflix, fiscal 2022
  - sentence: Netflix reported capital expenditures of $408 million in fiscal 2022.
  - stated: $408 million (means 408000000, rounding unit 1000000)
  - true value: 407729000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528025000044/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-NFLX-011  (clean)

In fiscal 2022, Netflix recorded capital expenditures of $407.7 million. At the end of fiscal year 2022, Netflix reported stockholders' equity of $20.78 billion. For fiscal year 2022, Netflix's diluted earnings per share came to $9.95. Netflix reported revenue of $31,616 million in FY2022. Netflix reported cash flow from operating activities of $2.0 billion in fiscal 2022.

- **dev-NFLX-011-c0** `capex`, Netflix, fiscal 2022
  - sentence: In fiscal 2022, Netflix recorded capital expenditures of $407.7 million.
  - stated: $407.7 million (means 407700000.0, rounding unit 100000)
  - true value: 407729000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528025000044/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-011-c1** `stockholders_equity`, Netflix, fiscal 2022
  - sentence: At the end of fiscal year 2022, Netflix reported stockholders' equity of $20.78 billion.
  - stated: $20.78 billion (means 20780000000.00, rounding unit 10000000)
  - true value: 20777401000  | concept `StockholdersEquity`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-011-c2** `eps_diluted`, Netflix, fiscal 2022
  - sentence: For fiscal year 2022, Netflix's diluted earnings per share came to $9.95.
  - stated: $9.95 (means 9.95, rounding unit 0.01)
  - true value: 9.95  | concept `EarningsPerShareDiluted`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528025000044/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-011-c3** `revenue`, Netflix, fiscal 2022
  - sentence: Netflix reported revenue of $31,616 million in FY2022.
  - stated: $31,616 million (means 31616000000, rounding unit 1000000)
  - true value: 31615550000  | concept `Revenues`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528025000044/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-NFLX-011-c4** `operating_cash_flow`, Netflix, fiscal 2022
  - sentence: Netflix reported cash flow from operating activities of $2.0 billion in fiscal 2022.
  - stated: $2.0 billion (means 2000000000.0, rounding unit 100000000)
  - true value: 2026257000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2022-12-31
  - filing: https://www.sec.gov/Archives/edgar/data/1065280/000106528025000044/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-AAPL-004  (clean)

At the end of fiscal year 2026, Apple reported stockholders' equity of $112.09 billion. Apple reported capital expenditures of $9.04 billion in FY2026. In FY2026, Apple recorded diluted earnings per share of $8.98.

- **dev-AAPL-004-c0** `stockholders_equity`, Apple, fiscal 2026
  - sentence: At the end of fiscal year 2026, Apple reported stockholders' equity of $112.09 billion.
  - stated: $112.09 billion (means 112090000000.00, rounding unit 10000000)
  - true value: 112093000000  | concept `StockholdersEquity`, period ends 2026-09-26
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-004-c1** `capex`, Apple, fiscal 2026
  - sentence: Apple reported capital expenditures of $9.04 billion in FY2026.
  - stated: $9.04 billion (means 9040000000.00, rounding unit 10000000)
  - true value: 9041000000  | concept `PaymentsToAcquirePropertyPlantAndEquipment`, period ends 2026-09-26
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-004-c2** `eps_diluted`, Apple, fiscal 2026
  - sentence: In FY2026, Apple recorded diluted earnings per share of $8.98.
  - stated: $8.98 (means 8.98, rounding unit 0.01)
  - true value: 8.98  | concept `EarningsPerShareDiluted`, period ends 2026-09-26
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

## dev-AAPL-037  (has error)

In FY2022, Apple recorded operating income of $17.81 billion. In fiscal 2022, Apple recorded gross profit of $170,782 million. In FY2022, Apple recorded cash flow from operating activities of $122.2 billion. Apple reported diluted earnings per share of $9.95 in fiscal year 2022. At the end of fiscal year 2022, Apple reported cash and cash equivalents of $23.65 billion.

- **dev-AAPL-037-c0** `operating_income`, Apple, fiscal 2022
  - sentence: In FY2022, Apple recorded operating income of $17.81 billion.
  - stated: $17.81 billion (means 17810000000.00, rounding unit 10000000)
  - true value: 119437000000  | concept `OperatingIncomeLoss`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/
  - generator label: **incorrect** (misattribution via entity_swap), number really from: Procter & Gamble
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-037-c1** `gross_profit`, Apple, fiscal 2022
  - sentence: In fiscal 2022, Apple recorded gross profit of $170,782 million.
  - stated: $170,782 million (means 170782000000, rounding unit 1000000)
  - true value: 170782000000  | concept `GrossProfit`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-037-c2** `operating_cash_flow`, Apple, fiscal 2022
  - sentence: In FY2022, Apple recorded cash flow from operating activities of $122.2 billion.
  - stated: $122.2 billion (means 122200000000.0, rounding unit 100000000)
  - true value: 122151000000  | concept `NetCashProvidedByUsedInOperatingActivities`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-037-c3** `eps_diluted`, Apple, fiscal 2022
  - sentence: Apple reported diluted earnings per share of $9.95 in fiscal year 2022.
  - stated: $9.95 (means 9.95, rounding unit 0.01)
  - true value: 6.11  | concept `EarningsPerShareDiluted`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/
  - generator label: **incorrect** (misattribution via entity_swap), number really from: Netflix
  - [ ] true value matches the filing    - [ ] label is right

- **dev-AAPL-037-c4** `cash`, Apple, fiscal 2022
  - sentence: At the end of fiscal year 2022, Apple reported cash and cash equivalents of $23.65 billion.
  - stated: $23.65 billion (means 23650000000.00, rounding unit 10000000)
  - true value: 23646000000  | concept `CashAndCashEquivalentsAtCarryingValue`, period ends 2022-09-24
  - filing: https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/
  - generator label: **correct**
  - [ ] true value matches the filing    - [ ] label is right

