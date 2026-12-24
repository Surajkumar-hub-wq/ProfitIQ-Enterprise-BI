# Power BI Desktop implementation guide

The repository includes an editable **PBIP project** (eight pages and 72 visual definitions), a TMSL semantic model, TMDL view script, M queries and an importable theme. A verified PBIX is not included. The Python Streamlit dashboard is a separate working application, not a substitute for native Power BI.

## Quick path: open the generated PBIP project

**Windows shortcut (no Python required):** Extract the complete repository ZIP, close any open ProfitIQ Desktop project, and run the reviewed root-level `Open-ProfitIQ.cmd`. It locates the seven CSV files, rewrites only the DataFolder value in the native model, and requests Power BI Desktop to open the PBIP. If file association is missing, open `native/ProfitIQ.pbip` from Desktop manually. The launcher is provided as a convenience and has not been executed on Windows in this environment. Alternatively use the Python generator steps below.

1. Clone or download the full repository into a permanent Windows folder; install free Power BI Desktop.
2. In a terminal at the repo root, install requirements and run `python -m src.build_pbip --data-folder "C:/path/to/ProfitIQ/data"`. This regenerates `native/` with your absolute data path. Do this before manually customizing the native pages; regeneration overwrites generated definitions.
3. Open `native/ProfitIQ.pbip` in Desktop. If prompted, enable the Power BI project and enhanced report format options. Refresh data. Choose the theme from `powerbi/ProfitIQ-theme.json` if desired.
4. After a successful refresh, open DAX Query View and paste/run [desktop-verification.dax](desktop-verification.dax). Compare every Actual and Expected value. Check the date table, eight report pages, visual fields, slicer behavior (scenario select one change), whole-month finance measures, and reconciliation checks below. Save As `ProfitIQ.pbix` only after verification.
5. If Desktop rejects the source, use the manual TMDL/M path below. The project passed static checks and the latest Windows run opened/refreshed it and completed 13 DAX reconciliation checks before save. PBIX export/reopen and full visual testing remain pending.

## 1. Build semantic model (fallback manual path)
1. Extract the project to a permanent folder. Install Power BI Desktop on Windows.
2. Start a new blank Power BI file. Disable Auto date/time for this file. Open TMDL view (upgrade model compatibility if prompted).
3. Open `powerbi/ProfitIQ-model.tmdl`, replace the literal `C:/ProfitIQ/data` with the extracted data folder (use forward slashes). Paste the full script in a new TMDL script tab. Preview and Apply; refresh the model. This script is intended for a **blank** model; createOrReplace can replace matching names in an existing model. Native execution is not verified in this environment.
4. If your Desktop version rejects the script, use each individual `.pq` file in Power Query Advanced Editor. Create a text parameter named DataFolder first. Name tables exactly as filenames (without .pq). Create the scenario table via Enter data: one decimal column `change` with -0.2, -0.1, 0, 0.1, 0.2. Use Model view for the relationships below and New measure for the DAX in measures.dax (one expression at a time). 
5. Mark dim_date as a date table using date. Verify continuous unique dates. Relationships must be many-to-one, single direction from dimensions to facts; do not join facts directly. 
6. View > Themes > Browse for themes > ProfitIQ-theme.json.
7. Build the eight pages from the field mapping below, sync Year/Month/Region/Branch slicers as appropriate, save as ProfitIQ.pbix. Use month/year slicers (not date-day selection) for budget/stock/opex. Avoid product/customer filters on finance pages.

## 2. Relationship map
| Dimension | Key | Fact tables |
|---|---|---|
| dim_date | date | fact_sales, fact_finance, fact_inventory |
| dim_branch | branch_id | all facts |
| dim_product | product_id | fact_sales, fact_inventory |
| dim_customer | customer_id | fact_sales |
| scenario | change | disconnected |

Finance is monthly/branch; inventory is monthly/branch/product; sales are transaction-line (one row represents one fictional order). The monthly facts store month start in date. Monthly-level finance/inventory measures cannot be meaningfully allocated to individual product/customer or partial months. Use whole-month selections. Disable inappropriate slicer interactions. Operating expenses are branch-level and operating profit is not attributed to SKUs.

## 3. Eight native report pages and optional enhancements
| Page | KPI cards | Main visual fields |
|---|---|---|
| Executive Overview | Net Revenue, Gross Profit, Operating Profit, Gross Margin % | Line: dim_date[month] and Net Revenue; bar: dim_product[category] and Net Revenue; branch table revenue + operating profit |
| Financial Analytics | Gross Sales, Discounts, Refunds, Cost of Goods Sold, Operating Expenses | Matrix of measures; monthly gross/operating profit line; category gross profit bar |
| Sales Intelligence | Orders, Average Order Value, Net Units, Return Unit Rate % | Category bar, product matrix sorted by Gross Profit, branch/region breakdown |
| Budget vs Actual | Revenue Budget, Net Revenue, Revenue Variance, Budget Attainment % | Clustered columns by month: Net Revenue/Revenue Budget; branch matrix; variance conditional format |
| Inventory Intelligence | Ending Stock Value, Low Stock Positions, Inventory Turnover, Zero Stock Positions | Category stock value; branch/product matrix; conditional format reorder positions |
| Customer Analytics | Active Customers, Repeat Customers, Repeat Customer %, Revenue per Customer | Segment bar, month revenue trend, customers table with Orders/Net Revenue |
| Forecasting & Scenarios | Trailing 3M Revenue Baseline, Scenario Revenue, Scenario Revenue Delta | Monthly Net Revenue line, scenario[change] single-select slicer |
| Business Insights | Revenue Variance, Gross Margin %, Operating Profit, Low Stock Positions | Top products by Gross Profit, monthly variance, explanatory text; optional drillthrough on branch |

Use 16:9 canvases, teal primary / amber exceptions, title above chart, clear currency and period labels. Configure drillthrough from branch visuals with dim_branch[branch], and tooltips showing orders, net revenue, margin. Bookmarks may store default filters and navigation; test before sharing. Use report page navigation buttons. On forecasting page the baseline ends at the latest selected calendar month; require three months history. It is descriptive sensitivity, not a machine-learning forecast.

## 4. RLS (optional manual setup)
In Manage Roles, create a role NorthView with filter on dim_branch: `[region] = "North"`. Test using View as. It filters related facts through one-way relationships; model owners are not restricted by Desktop role simulation. Production dynamic identity mapping and service publishing are not implemented.

## 5. Validation in Desktop
- Run refresh and verify fact rows and totals against docs/reconciliation.json.
- Filter to one branch and one whole month; reconcile with SQL monthly_branch.
- Test product/customer filters do not display unsupported budget/opex measures.
- Check same month prior year, first year BLANK, low stock latest month, and scenario ±10%.
- Test native visuals, bookmarks, drillthrough, navigation, RLS role and Performance Analyzer locally. Record screenshots and timings; don't claim results until executed.

Official references:
- https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-tmdl-view
- https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view/
