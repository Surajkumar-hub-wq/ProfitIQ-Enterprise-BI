# Verification status

- Python dataset validation and negative-case tests: see actual logs and reconciliation JSON.
- Browser preview: see preview-test-log.txt if present.
- Generated native PBIP/PBIR source: 8 report pages, 72 visual definitions, 8 model tables, 9 relationships and 56 measures. All 86 schema-bearing JSON files validated against Microsoft public JSON schemas; model.bim was checked structurally, not parsed by Analysis Services. Six Python tests passed, including generated model/visual references and canvas bounds. Desktop loading, actual DAX evaluation, M refresh and visuals remain unverified.
- TMDL, DAX and M: generated source, not executed on Windows Power BI Desktop; native compatibility, model refresh and visual/RLS/Performance Analyzer checks pending.
- PostgreSQL: schema creation, CSV load and analytics scripts executed successfully in the disposable PostgreSQL GitHub Actions service.
- GitHub Actions: [successful quality run](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51021671577) verified Python generation, unit tests, validation, and all three PostgreSQL script execution steps. This is integration evidence, not a production deployment.
- No PBIX, PBIT, published Power BI Service report or paid service is represented as completed.
- JavaScript render logic was tested in Node with a DOM stub over all 288 page/filter combinations and a scenario change. Chromium launch failed (missing binary), so actual browser visual/interaction testing is not claimed.

- First experimental Windows runner: Microsoft Desktop version 2.161.851.0 installed and launched successfully, but reported a case-insensitive COGS measure/column collision. [Failed run](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51251656695). Renamed measure to `Cost of Goods Sold`, updated its DAX references and added a static case-insensitive duplicate check; all six Python tests passed again. Subsequent Desktop export must still be verified.

- Second [experimental Windows run](https://github.com/Surajkumar-hub-wq/ProfitIQ-Enterprise-BI/actions/runs/51253207376) successfully opened ProfitIQ in Desktop and displayed the report visuals before refresh. The automation did not recognize the current app window title (`ProfitIQ` instead of `ProfitIQ - Power BI Desktop`); no PBIX was created. The title detection, refresh command and live local-model detection have been adjusted for a subsequent retry. Runtime DAX and save/reopen are still pending.
