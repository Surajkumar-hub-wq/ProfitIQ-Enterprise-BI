# Verification status

- Python dataset validation and negative-case tests: see actual logs and reconciliation JSON.
- Browser preview: see preview-test-log.txt if present.
- TMDL, DAX and M: generated source, not executed on Windows Power BI Desktop; native compatibility, model refresh and visual/RLS/Performance Analyzer checks pending.
- PostgreSQL: schema and query scripts supplied; no running PostgreSQL client/server in build environment; integration execution pending.
- GitHub Actions workflow is configured, not executed on GitHub in this build.
- No PBIX, PBIT, published Power BI Service report or paid service is represented as completed.
- JavaScript render logic was tested in Node with a DOM stub over all 288 page/filter combinations and a scenario change. Chromium launch failed (missing binary), so actual browser visual/interaction testing is not claimed.
