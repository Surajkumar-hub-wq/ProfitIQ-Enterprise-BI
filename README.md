# ProfitIQ — Enterprise Business Intelligence & Financial Analytics

**Portfolio project by Suraj Kumar | BI Analyst · Summer Internship 2027**

Analyze fictional multi-branch retail operations across sales, profit, budget, inventory and customers. ProfitIQ combines a Python/Streamlit dashboard, PostgreSQL analytics and a native Power BI project. No paid services are required.

[![Python and PostgreSQL CI](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/workflows/ci.yml/badge.svg)](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/workflows/ci.yml)

## Run the Python dashboard

Python 3.12 recommended. Download or clone the **entire** repository and open a terminal in the root folder. The seven generated CSVs are already included.

```sh
python -m venv .venv
```

On Windows Command Prompt: `.venv\Scripts\activate.bat`. On Linux/macOS: `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501). Choose a dashboard page, year and branch in the sidebar. The scenario page has an adjustable slider; export monthly metrics as CSV with the sidebar download button. All custom dashboard code is Python, using Pandas, Streamlit and Plotly; no handwritten HTML, CSS or JavaScript is needed. The dashboard reads the packaged CSVs, not a live database. PostgreSQL and Power BI remain separate, compatible deliverables.

| Dashboard page | Key purpose |
|---|---|
| Executive Overview | Revenue, gross/operating profit, margin and branch comparison |
| Financial Analytics | Profit & loss, discounts, refunds, COGS and expenses |
| Sales Intelligence | Orders, average order value, returns and profitable products |
| Budget vs Actual | Monthly budget, actual, variance and attainment |
| Inventory Intelligence | Latest stock value, reorder positions and turnover |
| Customer Analytics | Repeat customers, segment revenue and revenue per customer |
| Forecasting & Scenarios | Three-month trailing baseline and sensitivity slider |
| Business Insights | Data-driven findings and areas to investigate |

## Free hosting (optional)

Deploy the Python dashboard on Streamlit Community Cloud with repository `Surajkumar-hub-wq/ProfitIQ-Enterprise-BI`, branch `main`, and entry point `app.py`. Alternatively, a [Render Blueprint](render.yaml) configures an explicitly free Python web service. The app reads packaged CSV data; no paid database or credentials are needed. See [deployment setup](docs/deployment.md). Public deployment has not been verified yet.

## Architecture

```mermaid
flowchart LR
    A[Deterministic Python generator] --> B[Seven CSV tables]
    B --> C[Python validation]
    C --> D[PostgreSQL constraints and SQL analytics]
    C --> E[Power Query import]
    E --> F[Power BI semantic model and DAX]
    F --> G[Eight native report pages]
    C --> H[Pandas KPI aggregation]
    H --> I[Streamlit and Plotly dashboard]
```

Four shared dimensions (date, branch, product, customer) and three fact tables (sales, monthly finance, monthly inventory) form a star schema. The native Power BI scenario parameter is disconnected. Facts are aggregated independently to avoid inflating budgets or expenses through fact-to-fact joins. See [metric governance](docs/model.md).

The dataset is reproducible (seed 2027): **120,000 sales rows, 8 branches, 120 products, 8,000 customers and 36 months (2024–2026)**. All figures and records are fictional.

## Validation and reproducibility

```sh
python -m src.generate
python -m src.validate
python -m unittest discover -s tests -v
python -m src.build_model
```

Regeneration is optional for the first run. The tests cover the data contract, invalid data, native report structure, financial totals, all 36 year/branch scopes, 288 Streamlit page/filter combinations and scenario adjustment. Streamlit AppTest verifies application execution and widget behavior programmatically; it is not a full-browser visual test. See [verification](docs/verification.md).

### PostgreSQL

Use a fresh local database. With Docker installed, `docker compose up -d` starts PostgreSQL 16; alternatively use a local PostgreSQL server. Set PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE for psql, then run:

```sh
psql -v ON_ERROR_STOP=1 -f sql/schema.sql
psql -v ON_ERROR_STOP=1 -f sql/load.psql
psql -v ON_ERROR_STOP=1 -f sql/analytics.sql
```

The loader is single-run into empty tables and rolls back on conflicts. Local credentials are demo-only. No production database or cloud hosting is required.

### Native Power BI (separate dashboard)

The editable [Power BI Project (PBIP)](native/ProfitIQ.pbip) contains eight PBIR pages, 72 visual definitions, 56 DAX measures and nine relationships. All 86 schema-bearing JSON files passed Microsoft JSON-schema validation. On Windows, run `Open-ProfitIQ.cmd` after extracting the complete repository, or configure the data path using `python -m src.build_pbip --data-folder "C:/path/to/ProfitIQ/data"` and open `native/ProfitIQ.pbip` in Power BI Desktop.

Refresh and apply changes, then run [desktop-verification.dax](docs/desktop-verification.dax). The [Windows runner](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51260749541) opened and refreshed the native report; all 13 DAX reconciliation checks passed before saving. Automatic Save As failed, so **a verified PBIX is not included**. Save manually as PBIX and reopen to verify. See [Power BI implementation guide](docs/power-bi-build.md).

## Repository map

| Path | Purpose |
|---|---|
| app.py | Python Streamlit dashboard and Plotly visuals |
| src/dashboard.py | UI-independent financial analytics and filtering |
| data/ | Packaged synthetic CSVs |
| src/ | Dataset generator, validation and model builders |
| sql/ | PostgreSQL schema, loading and analytics |
| powerbi/ | TMDL script, DAX measures, M queries, theme |
| native/ | Editable Power BI project |
| tests/ | Integrity, model, analytics and Streamlit tests |
| docs/ | Model governance, setup, reconciliation and verification |

## Evidence and limitations

See [reconciliation](docs/reconciliation.json), [verification](docs/verification.md) and the [successful Python/PostgreSQL CI run](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51598003177). All results are synthetic: no actual customer data, real profits, production deployment or measured business impact. The scenario baseline is descriptive sensitivity, not a trained forecast. No paid services were used.

## Recruiter demo (3 minutes)

1. Open Executive Overview and switch year/branch.
2. Show profit & loss and reconcile revenue and operating profit.
3. Review the budget variance, latest inventory snapshot and scenario slider.
4. Explain the star schema, SQL analytics, Python validations and dashboard tests.
5. Demonstrate native Power BI separately on Windows after refreshing.
