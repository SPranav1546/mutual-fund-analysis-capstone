# Bluestocks Mutual Fund Analytics Dashboard — Implementation Notes

**Final PBIX:** `dashboard/final/bluestock_mf_dashboard.pbix` (`1,628,270` bytes, opens on `Industry Overview`)  
**Exported PDF:** `dashboard/final/Dashboard.pdf` (`678,610` bytes, native Power BI Desktop Export to PDF — 4 visible report pages)  
**Fresh Screenshots:**
- `dashboard/final/Industry_Overview.png`
- `dashboard/final/Fund_Performance.png`
- `dashboard/final/Investor_Analytics.png`
- `dashboard/final/SIP_Market_Trends.png`

*(Pre-audit backup retained at `dashboard/bluestock_mf_dashboard.backup_before_final_audit.pbix`.)*

---

## 1. Report Pages & Visual Inventory

All pages use a 1280 × 720 (16:9) canvas with the custom `BluestocksTheme.json` palette (Navy `#102A43`, Secondary Navy `#243B53`, Blue `#1687E8`, Green `#16A085`, Amber Warning `#E6A23C`, Light Background `#F4F7FB`).

### Page 1 — Industry Overview (Visible, Default Landing Page)
- **Slicers:** Fund House (`DimAMC[fund_house]`), Year (`DimDate[Year]`)
- **Dataset Scope Notice:** Explicitly notes sample scope (40 schemes across 10 AMCs) vs external industry reference.
- **KPI Cards:** Latest Total AUM (10 AMCs), Latest Monthly SIP Inflows (₹ Cr), Latest Total Folios (Crore), Schemes in Dataset (FundMaster).
- **Visuals:**
  - *AUM Trend – Top 10 AMCs (₹ Lakh Crore)* — Line chart (`DimDate[Year Month]` × `[AUM Trend (Lakh Cr)]`), 9 period-end reporting dates (Mar 2022–Dec 2025).
  - *Latest AUM by AMC (₹ Lakh Crore)* — Horizontal clustered bar chart sorted descending across all 10 AMCs.
  - *AMC Market Share* — Donut chart (`DimAMC[fund_house]` × `[Latest AUM by AMC (Lakh Cr)]`).
  - *Folio Trend by Category (Cr)* — Multi-series line chart (`Equity`, `Debt`, `Hybrid` folios, 2022–2025).

### Page 2 — Fund Performance (Visible)
- **Slicers:** Fund House, Category, Plan (filter KPIs, scatter plot, scorecard, and NAV chart); Scheme, Benchmark, Date Range (scoped via Edit Interactions to filter the NAV vs Benchmark chart only).
- **KPI Cards:** Avg 1-Year Return (%), Avg 3-Year Return (%), Avg Sharpe Ratio, Avg Annualised Std Dev (%).
- **Visuals:**
  - *Risk vs Return by Scheme (AMFI Code)* — Scatter chart: 1 bubble per `DimFund[amfi_code]` (40 bubbles), X = `[Average 3Y Return (%)]`, Y = `[Average Standard Deviation (%)]`, Size = `[Fund AUM (Cr)]`, Legend = `DimFund[category]`.
  - *NAV vs Benchmark Indexed Growth* — Dual-series line chart independently indexed to 100 at the first trading date in the selected range.
  - *Fund Performance Scorecard* — Sortable table (`tableEx`) with conditional formatting (positive/negative return font colors, Sharpe ratio gradient) and right-click drill-through to `Fund NAV Detail`.
- **Disclosure:** Explicitly flags AMFI audit status (`33 MISMATCH`, `7 REVIEW`) and provisional/exploratory status.

### Page 3 — Investor Analytics (Visible, Simulated Data)
- **Slicers:** State, Age Group, City Tier, Gender, Transaction Type.
- **Simulated Data Banner:** Explicitly states records are synthetically generated (`32,778` rows, Jan 2024–May 2025).
- **KPI Cards:** Total Investors (Distinct), Total Transaction Value (₹ Cr), Total SIP Transactions, Average SIP Amount (₹).
- **Visuals:**
  - *Transaction Value by State (₹ Crore)* — Horizontal bar chart sorted descending.
  - *Transaction Type Mix (Txn Count)* — Donut chart (`SIP`, `Lumpsum`, `Redemption`).
  - *T30 vs B30 Transaction Value (₹ Cr)* — Clustered column chart.
  - *Age Group vs Average SIP Amount (₹)* — Clustered column chart (`18-25` to `56+`).
  - *Monthly Transaction Volume (Count)* — Line chart (`Jan 2024`–`May 2025`).

### Page 4 — SIP & Market Trends (Visible)
- **Slicers:** Financial Year (`FY22`–`FY26` only; unsupported `FY27` excluded), Category (`CategoryInflows[category]`), Date Range (`2022-01-01` to `2025-12-31`; unsupported 2026 dates excluded).
- **Coverage Notice:** States SIP & Nifty 50 overlap (48 months, Jan 2022–Dec 2025) and Category Flows coverage (FY25, Apr 2024–Mar 2025, 12 months).
- **KPI Cards:** Latest SIP Inflows (₹ Cr), Latest Active SIP Accounts (Cr), Latest New SIP Accounts (Lakh), Latest SIP AUM (₹ Lakh Cr).
- **Visuals:**
  - *SIP Inflows (₹ Cr) vs Nifty 50 (Indexed = 100)* — Dual-axis combo chart (`Jan 2022`–`Dec 2025`).
  - *SIP AUM & Active Accounts Trend* — Dual-axis combo chart (`Jan 2022`–`Dec 2025`).
  - *Category Net Inflow Heatmap – FY25 (₹ Crore)* — Matrix (`pivotTable`) ordered chronologically `Apr 24`–`Mar 25` with diverging conditional shading.
  - *Top 5 Categories by Net Inflow – FY25* — Horizontal bar chart with Top 5 filter, explicit FY25 date filter, and full `₹ Crore` data labels (e.g., `₹4,51,275` rather than `₹0.45M`).

### Page 5 — Fund NAV Detail (Hidden Drill-Through Target Page)
- **Drill-Through Binding:** Native Power BI drill-through on `DimFund[amfi_code]` (`Keep all filters: On`, hidden in view mode, accessed via right-click on an AMFI code row in the Page 2 scorecard).
- **Navigation:** Solid navy `Back` button returning to source page.
- **Metadata Header:** Single-scheme guarded measures led by **`AMFI Code (Primary ID)`**, followed by `Scheme Name (Provisional)`, `Fund House`, `Category`, `Sub-Category`, `Plan`, and `AMFI Audit Status` (eliminates cross-scheme `Min()` mixing such as `Debt | ELSS`).
- **KPI Cards:** Latest Available NAV, First NAV Date (Range), Latest NAV Date (Range), Period Change (%) — all guarded by `HASONEVALUE(DimFund[amfi_code])`.
- **Controls & Dynamic Warning:** Date Range slicer, Benchmark Index slicer, and amber **`AMFI IDENTITY & MAPPING AUDIT WARNING`** banner displaying `[Scheme Identity Warning]`.
- **Charts:**
  - *Historical NAV Trend (₹ per Unit · Exploratory)* — Continuous date axis line chart.
  - *Indexed Growth vs Benchmark (Exploratory)* — Dual-line indexed comparison (`NAV Indexed to 100` vs `Benchmark Indexed to 100`).
- **Holdings Validation Gate:** Amber **`VERIFIED HOLDINGS STATUS`** banner (`[Holdings Validation Status]`) directly above the *Portfolio Holdings — Validated Schemes Only (Gate Active)* table, filtered by `[Holdings Display Allowed] = 1` so unvalidated holdings are suppressed until AMFI identity and holdings mapping are verified.

---

## 2. Data Model & Active Relationships

The semantic model contains **17 tables** (including `Measures (2)` holding **64 DAX measures**) and **13 active non-LocalDateTable relationships** (all single-direction, many-to-one):

| Fact / Bridge Table | Foreign Key | Dimension Table | Key | Cardinality | Cross-Filter |
| --- | --- | --- | --- | --- | --- |
| `NAVHistory` | `amfi_code` | `DimFund` | `amfi_code` | *:1 | Single |
| `Transactions` | `amfi_code` | `DimFund` | `amfi_code` | *:1 | Single |
| `Holdings` | `amfi_code` | `DimFund` | `amfi_code` | *:1 | Single |
| `SchemePerformance` | `amfi_code` | `DimFund` | `amfi_code` | *:1 | Single |
| `DimFund` | `fund_house` | `DimAMC` | `fund_house` | *:1 | Single |
| `AUM` | `fund_house` | `DimAMC` | `fund_house` | *:1 | Single |
| `NAVHistory` | `date` | `DimDate` | `Date` | *:1 | Single |
| `Transactions` | `transaction_date` | `DimDate` | `Date` | *:1 | Single |
| `AUM` | `date` | `DimDate` | `Date` | *:1 | Single |
| `SIPInflows` | `month` | `DimDate` | `Date` | *:1 | Single |
| `CategoryInflows` | `month` | `DimDate` | `Date` | *:1 | Single |
| `Benchmarks` | `date` | `DimDate` | `Date` | *:1 | Single |
| `FolioCount` | `month` | `DimDate` | `Date` | *:1 | Single |

*Note on `DimDate`:* Calculated calendar table covering `2022-01-01` to `2026-12-31` with `Year`, `Month Number`, `Month`, `Month Year`, `Year Month` (sorted by `YearMonthNum`), `Short Month Year` (sorted by `YearMonthNum`), `Quarter`, `Year Quarter`, `Financial Year`, and `FY Month Sort`.  
*Note on `DimFund`:* Includes calculated columns `Fund Label`, `Display Scheme`, and `AMFI Audit Status` (`"REVIEW"` for 7 codes: `100016`, `100025`, `102886`, `102887`, `118635`, `119598`, `148568`; `"MISMATCH"` for the remaining 33 codes).

---

## 3. Important DAX Measures (in `Measures (2)`)

Total: **64 measures** across 5 display folders:

- **01 Industry Overview:**
  - `Total AUM (Lakh Cr)` — Period-end total using `MAX(AUM[date])` to prevent summing across reporting dates (`62.74`, not `391.76`).
  - `AUM Trend (Lakh Cr)` — Period-end AUM per date slice (`VAR PeriodLatest = MAX(AUM[date])`).
  - `Latest AUM by AMC (Lakh Cr)` — Latest period AUM per AMC respecting `DimDate` and `ALLSELECTED(DimAMC)`.
  - `AMC Market Share (%)`, `Latest SIP Inflows (Cr)`, `Latest Folios (Cr)`, `Schemes in Dataset`, `Fund Houses`.
- **02 Fund Performance:**
  - `Average 1Y Return (%)`, `Average 3Y Return (%)`, `Average 5Y Return (%)`, `Average Standard Deviation (%)`, `Average Sharpe Ratio`, `Average Sortino Ratio`, `Average Alpha (%)`, `Average Beta`, `Average Max Drawdown (%)`, `Average Expense Ratio (%)`, `Fund AUM (Cr)`.
  - `NAV Indexed to 100`, `Benchmark Indexed to 100` — Independently indexed to 100 at first available trading date in `ALLSELECTED(DimDate)`.
  - `Selected Scheme Label` — Leads with `AMFI <code>` and marks non-verified names `(Provisional: ...)`.
  - `Selected NAV` — Guarded by `HASONEVALUE(DimFund[amfi_code])`.
- **03 Investor Analytics:**
  - `Total Investors`, `Total Transaction Count`, `Total Transaction Amount (INR)` / `(Cr)`, `Average Transaction Amount (INR)`, `SIP Transaction Count`, `Lumpsum Transaction Count`, `Redemption Transaction Count`, `Average SIP Amount (INR)`, `Monthly Transaction Count`, `T30 Transaction Share (%)`, `SIP Share (%)`.
- **04 SIP & Market Trends:**
  - `SIP Inflow (Cr)`, `Active SIP Accounts (Cr)`, `New SIP Accounts (Lakh)`, `SIP AUM (Lakh Cr)`, `SIP YoY Growth (%)`, `Category Net Inflow (Cr)`, `FY25 Net Inflow (Cr)`, `Nifty 50 Close`, `Nifty 50 Indexed Value`.
- **05 Fund NAV Detail:**
  - `Latest NAV`, `First NAV Date`, `Latest NAV Date`, `NAV Period Change (%)` — All guarded by `HASONEVALUE(DimFund[amfi_code])`.
  - `Selected AMFI Code`, `Selected Scheme Name (Provisional)`, `Selected Fund House`, `Selected Category`, `Selected Sub-Category`, `Selected Plan`, `Selected AMFI Audit Status` — Eliminates cross-scheme `Min()` mixing.
  - `Scheme Identity Warning` — Dynamic warning text for `UNSELECTED`, `REVIEW`, `MISMATCH`, or `VERIFIED`.
  - `Holdings Display Allowed` — Gate flag (`1` only if single scheme selected **and** `AMFI Audit Status = "VERIFIED"`, otherwise `0`).
  - `Holdings Validation Status` — Dynamic explanation when verified holdings are unavailable or suppressed.

---

## 4. KPI Reconciliation (Cleaned CSVs vs Live Power BI DAX)

Verified directly against `data/processed/clean_*.csv` and live `msmdsrv` DAX queries:

| Page | KPI / Metric | Cleaned CSV Value | Live Power BI DAX | Match |
| --- | --- | --- | --- | --- |
| Industry Overview | Latest Total AUM (10 AMCs, 2025-12-31) | `62.74` L Cr | `62.74` L Cr | Exact |
| Industry Overview | Latest Monthly SIP Inflows (Dec 2025) | `31,002` Cr | `31,002` Cr | Exact |
| Industry Overview | Latest Total Folios (Dec 2025) | `26.12` Cr | `26.12` Cr | Exact |
| Industry Overview | Schemes in Dataset (`FundMaster`) | `40` | `40` | Exact |
| Industry Overview | Fund Houses (`DimAMC`) | `10` | `10` | Exact |
| Fund Performance | Avg 1-Year Return | `14.38%` | `14.376%` | Exact |
| Fund Performance | Avg 3-Year Return | `14.09%` | `14.089%` | Exact |
| Fund Performance | Avg Sharpe Ratio | `1.36` | `1.36175` | Exact |
| Fund Performance | Avg Annualised Std Dev | `14.96%` | `14.9625%` | Exact |
| Investor Analytics | Distinct Investors | `5,000` | `5,000` | Exact |
| Investor Analytics | Total Transaction Value | `352.16` Cr | `352.158043` Cr | Exact |
| Investor Analytics | Total SIP Transactions | `19,716` | `19,716` | Exact |
| Investor Analytics | Average SIP Amount | `₹11,018.13` | `₹11,018.13` | Exact |
| Investor Analytics | T30 / B30 Transaction Value | `₹231.93 Cr` / `₹120.23 Cr` | `₹231.93 Cr` / `₹120.23 Cr` | Exact |
| SIP & Market Trends | Latest Active SIP Accounts | `9.35` Cr | `9.35` Cr | Exact |
| SIP & Market Trends | Latest New SIP Accounts | `9.80` L | `9.80` L | Exact |
| SIP & Market Trends | Latest SIP AUM | `15.90` L Cr | `15.90` L Cr | Exact |
| SIP & Market Trends | Total FY25 Category Net Inflow | `932,239` Cr | `932,239` Cr | Exact |
| SIP & Market Trends | FY25 Top 5 Categories (Cr) | Liquid `451,275`; Sectoral/Thematic `103,829`; Flexi Cap `63,989`; Large & Mid Cap `57,752`; Short Duration `55,530` | Exact match | Exact |
| Fund NAV Detail (`119598`) | Latest NAV / Period Change | `309.2050` / `+244.04%` | `309.205` / `+244.04%` | Exact |
| Fund NAV Detail (`119599`) | Latest NAV / Period Change | `105.4849` / `+9.36%` | `105.4849` / `+9.36%` | Exact |

---

## 5. Verification & Interaction Test Results

All tests executed against the live PBIX in Power BI Desktop / `msmdsrv`:

| Test | Input / Action | Verified Result | Status |
| --- | --- | --- | --- |
| Fund House slicer | `SBI Mutual Fund` | AUM `12.50 L Cr`, `5` schemes, Avg 3Y `15.252%` | Pass |
| Category slicer | `Debt` | `6` schemes, `6` scatter plot bubbles | Pass |
| Plan slicer | `Direct` / `Regular` | `8` schemes (`14.22%` 3Y) / `32` schemes (`14.06%` 3Y) | Pass |
| Combined scatter filter | `HDFC Mutual Fund` + `Equity` + `Direct` | `2` bubbles (`125497`, `125498`) | Pass |
| Date slicer | `Year = 2024` | AUM `52.68 L Cr`, SIP `26,459 Cr`, Folios `22.89 Cr`, Txns `23,210` | Pass |
| Date slicer (FY25) | `2024-04-01` to `2025-03-31` | Category Net Inflow `932,239 Cr`, SIP Sum `289,710 Cr` | Pass |
| State slicer | `Maharashtra` | `385` investors, `2,524` txns, `26.95 Cr` | Pass |
| Age Group slicer | `26-35` | `2,033` investors, `13,463` txns, Avg SIP `₹10,986.90` | Pass |
| Scorecard sorting (DAX + UI) | Clicked `Average 1Y Return (%)` header in UI; verified Top 3 order vs `Average 3Y Return (%)` | 3Y DESC: `119598`, `119599`, `101207`; 1Y DESC: `101207`, `119598`, `119095` | Pass |
| Right-click drill-through | Right-clicked AMFI `119598` → `Drill through` → `Fund NAV Detail` | Navigated to `Page 5 of 5`, `REVIEW` warning shown, holdings suppressed, exploratory NAV/benchmark rendered | Pass |
| Native PDF export | `File → Export → Export to PDF` | Generated `Dashboard.pdf` (`678,610` bytes, 4 visible pages) | Pass |

---

## 6. Data Limitations & Disclosures

1. **AMFI Scheme-Code Mapping Audit (`scheme_code_audit.csv`):** All **40 schemes** are currently unverified against external MFAPI metadata (**33 `MISMATCH`**, **7 `REVIEW`**, **0 `VERIFIED`**). Accordingly:
   - AMFI code is displayed as the primary identifier.
   - Scheme names/categories are marked **Provisional**.
   - Equity holdings on `Fund NAV Detail` are **intentionally suppressed** (`[Holdings Display Allowed] = 0`) until the AMFI-to-holdings mapping is validated.
   - NAV and benchmark comparisons on `Fund NAV Detail` are labelled **Exploratory**.
2. **Synthetic Investor Data:** `clean_investor_transactions.csv` (`32,778` rows, Jan 2024–May 2025) is synthetically generated for analytical demonstration; this is disclosed on-page in `Investor Analytics`.
3. **Dataset Scope vs Industry Total:** The model tracks a sample of **40 schemes across 10 AMCs** (AUM: 9 reporting dates, Mar 2022–Dec 2025; SIP: 48 months, Jan 2022–Dec 2025; Category Inflows: 12 months, Apr 2024–Mar 2025; NAV & Benchmarks: Jan 2022–May 2026). External industry totals (~₹81 L Cr / ~1,908 schemes) are shown only as reference context.
4. **PDF Export Scope:** Power BI Desktop's native `Export to PDF` exports all **4 visible report pages** (`Industry Overview`, `Fund Performance`, `Investor Analytics`, `SIP & Market Trends`). The hidden drill-through page (`Fund NAV Detail`) is omitted from the PDF by Power BI's default export behavior and remains fully accessible via right-click drill-through inside the PBIX.
5. **Minor Layout Notes:**
   - Viewing `Fund NAV Detail` directly without drilling through intentionally displays `(Blank)` KPI cards and no holdings rows to avoid misleading cross-scheme aggregations.
   - `SIP & Market Trends` combo charts include horizontal scrollbars to preserve readability across 48 monthly categories.
