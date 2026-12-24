# Free deployment

The Streamlit view reads the packaged CSV files and needs no database, API key, or paid service. It is distinct from the native Power BI report.

## Streamlit Community Cloud

1. Sign in at https://share.streamlit.io with a GitHub-connected account.
2. Create a new app using repository Surajkumar-hub-wq/ProfitIQ-Enterprise-BI, branch main, main file path app.py.
3. Select Python 3.12 if prompted and deploy.
4. Open the resulting public URL and check each page, select a different year and branch, test the scenario slider, and download monthly metrics.

## Render (alternative)

Use the repository's render.yaml via Render's New Blueprint flow. Confirm the service uses the Free instance type and do not purchase an upgrade. The blueprint installs dependencies and starts Streamlit on Render's PORT. No managed database is required. Free hosting may sleep or impose resource limits.

After successful deployment, record the actual public URL and a dated smoke-test result in README. Do not claim deployment before it is verified. No public service has been provisioned or verified as of this document.

Official references: https://docs.streamlit.io/deploy/streamlit-community-cloud and https://render.com/docs/infrastructure-as-code.
