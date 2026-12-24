# Verification status

- Python dataset validation and negative-case tests: see actual logs and reconciliation JSON.
- Python Streamlit dashboard: see dashboard-test-log.txt. Historical HTML-preview logs are retained only as past evidence.
- Generated native PBIP/PBIR source: 8 report pages, 72 visual definitions, 8 model tables, 9 relationships and 56 measures. All 86 schema-bearing JSON files validated against Microsoft public JSON schemas; model.bim was checked structurally, not parsed by Analysis Services. Six Python tests passed, including generated model/visual references and canvas bounds. Desktop refresh and 13 model DAX reconciliation checks passed in the later Windows run (see below); full native-page visual/interaction verification remains pending.
- TMDL, DAX and M: generated source; native PBIP opened and refreshed on Windows, with DAX checks passing before save. Full visual/RLS/Performance Analyzer checks remain pending.
- PostgreSQL: schema creation, CSV load and analytics scripts executed successfully in the disposable PostgreSQL GitHub Actions service.
- GitHub Actions: [successful quality run](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51021671577) verified Python generation, unit tests, validation, and all three PostgreSQL script execution steps. This is integration evidence, not a production deployment.
- No PBIX, PBIT, published Power BI Service report or paid service is represented as completed.
- JavaScript render logic was tested in Node with a DOM stub over all 288 page/filter combinations and a scenario change. Chromium launch failed (missing binary), so actual browser visual/interaction testing is not claimed.

- First experimental Windows runner: Microsoft Desktop version 2.161.851.0 installed and launched successfully, but reported a case-insensitive COGS measure/column collision. [Failed run](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51251656695). Renamed measure to `Cost of Goods Sold`, updated its DAX references and added a static case-insensitive duplicate check; all six Python tests passed again. Subsequent Desktop export must still be verified.

- Second [experimental Windows run](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51253207376) successfully opened ProfitIQ in Desktop and displayed the report visuals before refresh. The automation did not recognize the current app window title (`ProfitIQ` instead of `ProfitIQ - Power BI Desktop`); no PBIX was created. The title detection, refresh command and live local-model detection have been adjusted for a subsequent retry. Runtime DAX and save/reopen are still pending.

- Latest [Windows run](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51260749541): Desktop opened the report, refreshed data and passed all 13 DAX reconciliation checks. Save As dialog automation failed; PBIX export and independent reopen verification are not complete.

## Python dashboard migration (2026-12-24)

- Streamlit AppTest ran all 288 page/year/branch combinations and changed the scenario adjustment. All 10 unittest tests passed, including the original 6 Python data/model tests. All 36 scope reconciliations and full-scope verified totals passed.
- Local Streamlit HTTP health endpoint returned `ok`, and the app root returned an HTTP response. Browser visual smoke testing was attempted, but the installed Chromium launcher lacked its binary; a full-browser visual review is not claimed.
- Retired custom HTML/JavaScript preview and its obsolete implementation-specific tests after equivalent Python test coverage passed. Historical test logs are retained. Native Power BI files, SQL and original Python tests are unchanged.

- [Post-migration GitHub CI](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51598003177) completed successfully: dependency installation, reproducible data generation, the 10-test suite, data validation, and PostgreSQL schema, loading and analytics all passed. This is not a public-hosting test.
