# ProfitIQ — Enterprise Business Intelligence & Financial Analytics

**Portfolio project by Suraj Kumar | BI Analyst · Summer Internship 2027**

ProfitIQ is a synthetic multi-branch retail decision-support project: reconcile sales, margin, expenses, budget and inventory, then surface actions through a reproducible star schema and business KPI model. Designed for native Power BI Desktop, with a self-contained offline HTML preview that can be opened without a license or server.

[![Python and PostgreSQL CI](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/workflows/ci.yml/badge.svg)](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/workflows/ci.yml)

## Explore
Open `preview/ProfitIQ.html` in your browser. Eight pages, year and branch selectors, a scenario slider and computed metrics use packaged synthetic data. The preview is not a Power BI file. For native implementation use [Power BI setup](docs/power-bi-build.md). The repository now includes an editable [Power BI Project (PBIP)](native/ProfitIQ.pbip) with eight PBIR pages and a TMSL semantic model, plus TMDL, M and theme source. Native Desktop opening and refresh are not verified; a PBIX is not included.

| Business question | Report page |
|---|---|
| How is the business performing? | Executive Overview |
| Where is profit being lost? | Financial Analytics |
| Which products drive gross profit? | Sales Intelligence |
| Are we meeting plan? | Budget vs Actual |
| What stock requires review? | Inventory Intelligence |
| How valuable are repeat customers? | Customer Analytics |
| What happens under a change in sales assumptions? | Forecasting & Scenarios |
| What should management investigate next? | Business Insights |

## Architecture
```mermaid
flowchart LR
    A[Deterministic Python generator] --> B[Seven CSV tables]
    B --> C[Python validation]
    C --> D[PostgreSQL constraints and SQL analytics]
    C --> E[Power Query import]
    E --> F[Power BI semantic model: TMDL + DAX]
    F --> G[Eight Power BI page specifications]
    C --> H[Offline HTML report]
```

**Model:** Four shared dimensions (date, branch, product, customer) and three fact tables: sales, monthly finance, monthly inventory. Scenario is a disconnected parameter. Data grain, formulas and limitations are defined in [metric governance](docs/model.md). No fact-to-fact joins. Gross / net / operating profit are not interchangeable; budget and stock are month-grain metrics.

## Quick start
Python 3.12 recommended. On Windows create a venv and activate with `.venv\\Scripts\\activate`; on Linux/macOS use `source .venv/bin/activate`.
```sh
python -m venv .venv
pip install -r requirements.txt
python -m src.generate
python -m src.validate
python -m unittest discover -s tests -v
python -m src.build_model
python -m src.build_preview
```

The generated CSVs are already packaged, so regeneration is optional for first exploration. All records are fictional and reproducible (seed 2027): 120,000 sales rows, 8 branches, 120 products, 8,000 customer IDs, 36 months from 2024–2026. 

### PostgreSQL
Use a fresh local database (no production credentials). With Docker installed, `docker compose up -d` starts a local PostgreSQL 16 instance; alternatively use a local installed server. Set PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE for psql, then from repository root:
```sh
psql -v ON_ERROR_STOP=1 -f sql/schema.sql
psql -v ON_ERROR_STOP=1 -f sql/load.psql
psql -v ON_ERROR_STOP=1 -f sql/analytics.sql
```
The loader is single-run into empty tables; a rerun rolls back on conflicts. Use a fresh database to regenerate rather than deleting production data. Docker local credentials are demo-only. AWS or paid services are not needed.

### Native Power BI
Open the generated project via [native/ProfitIQ.pbip](native/ProfitIQ.pbip) after cloning or downloading the entire repository. Set the local DataFolder by running `python -m src.build_pbip --data-folder "C:/path/to/ProfitIQ/data"` before opening in Desktop. Eight pages, 72 visual definitions, 56 DAX measures and nine model relationships are included. All 86 schema-bearing JSON files passed Microsoft JSON-schema validation; this is not Desktop runtime validation. See the detailed guide below.

[Step-by-step model setup and report page mapping](docs/power-bi-build.md). Use TMDL view in a blank Desktop model to apply ProfitIQ-model.tmdl with your local data folder. Alternatively use the seven typed M queries, manually define relationships and add measures. Mark date table, import theme, verify and save PBIX. Power BI Desktop execution and native visual creation must be completed on Windows; no PBIX is simulated. Use the provided DAX as source; native formula/runtime verification is pending.

## Repository map
| Path | Purpose |
|---|---|
| data/ | synthetic CSVs, ready to import |
| src/ | generator, validation, TMDL and report preview builders |
| sql/ | PostgreSQL schema, transactional loading and analytic queries |
| powerbi/ | TMDL source script, 56 measures, M queries, theme |
| native/ | editable PBIP/PBIR and TMSL model source; Desktop validation pending |
| preview/ | eight-page standalone HTML report and template |
| tests/ | Python integrity and negative-case tests |
| docs/ | Power BI guide, data contract, reconciliation & verification |
| .github/workflows/ci.yml | configured Python + PostgreSQL CI workflow |

## Evidence and limitations
See [Python test log](docs/test-log.txt), [reconciliation](docs/reconciliation.json) and [verification](docs/verification.md). [Python and PostgreSQL CI passed](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51021671577): dataset generation, unit tests, validation, schema creation, CSV loading and analytics SQL all completed successfully. Native Power BI compatibility still requires Desktop verification. This is a learning/reference implementation: no actual customer data, real profits, production deployment, causality, or verified business impact. The scenario baseline is a trailing mean, not a trained forecast. No paid services used.

## Recruiter demo (3 minutes)
1. Show Executive Overview, switch year and branch.
2. Open Profit & Loss and budget variance; explain how net revenue and gross profit reconcile.
3. Demonstrate latest stock snapshot and changing scenario assumptions.
4. Show the fact/dimension grain, SQL monthly aggregation and quality tests; explain why direct fact joins inflate budgets.
5. Run native Power BI model locally before claiming Power BI report experience.
