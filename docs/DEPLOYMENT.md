# Streamlit Community Cloud deployment

The recommended hosting target for the portfolio dashboard is Streamlit Community Cloud, the same platform used for the PulseForge dashboard.

## Why this is a single-app deployment

The Streamlit pages load the committed `demo/` sample, model bundle, report tables and local policy notes directly. They do not call the FastAPI service. Therefore the seven-page dashboard can run as one Streamlit app; deploying FastAPI is not a prerequisite for the current UI.

The API remains available in the repository and can be hosted separately if external clients need `/predict`, `/whatif` or `/rank`. Do not try to start Streamlit and Uvicorn as two long-running processes inside one Community Cloud app.

## Repository configuration

- Entrypoint: `app/streamlit_app.py`
- Dependencies: `app/requirements.txt` (includes the root runtime requirements)
- Streamlit configuration: `.streamlit/config.toml`
- Bundled data and model: `demo/`
- No secrets or external database credentials are required for the offline demo.

Community Cloud initializes the app from the repository root. Keep the root `.streamlit/config.toml` in place and use forward-slash paths.

## Deploy

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with the GitHub account that owns this repository.
2. Connect/authorize GitHub access if prompted. The repository is public, but Streamlit still needs permission to read it.
3. Choose **Create app**.
4. Set repository to `gurusumiran25/claim-denial-intelligence-engine`.
5. Set branch to `main` after the deployment-preparation pull request is merged.
6. Set the main file path to `app/streamlit_app.py`.
7. In **Advanced settings**, choose **Python 3.11** to match the project's tested container runtime.
8. Leave Secrets empty; the offline demo does not require API keys.
9. Deploy and wait for dependency installation and app startup.

Streamlit assigns a `.streamlit.app` URL (or lets the owner choose an available subdomain). The actual URL is only known after the owner deploys the app.

## Verify the deployment

- The app opens without a Python import or missing-file error.
- The Overview page shows the claims represented, demo sample size and model version.
- Open all seven pages: Overview, Risk queue, Root causes, Model and drift, ROI simulator, Appeal copilot, and Ask the project.
- On Risk queue, confirm the claim table and what-if scenarios load.
- On Appeal copilot, confirm the evidence checkboxes and cite-or-abstain behavior work.
- On Ask the project, confirm retrieved answers include source sections.
- Confirm the synthetic-data disclaimer remains visible.

## Resource and data notes

- Community Cloud is a shared free hosting service with resource limits that may change. Large dependency installs or model/data loading can still fail if the app exceeds available resources; a successful deployment is not guaranteed solely by configuration.
- The UI uses the smaller committed `demo/` bundle, not the ~602 MB full-data build artifact. Do not add the full CMS training dataset to the hosted app.
- The app's feedback CSV is local to the running instance and should be treated as ephemeral, not as a durable audit log.
- This is a synthetic portfolio demo. Do not upload real patient information or present simulated-label metrics as validated payer performance.

## Optional FastAPI deployment

The FastAPI service is independent of the Streamlit UI. If API hosting is later required, deploy `src.serving.api:app` as its own web service using Uvicorn and set `APP_DATA_DIR=demo` and `MODELS_DIR=demo/model`. Verify `/health`, `/ready`, `/model` and `/docs`. A separate API host may have different sleep, quota and availability behavior; it is not required for the Streamlit dashboard.

## Previous Render setup

`render.yaml` and the earlier Render configuration are retained for reference and rollback. They are not needed for Streamlit Community Cloud.
