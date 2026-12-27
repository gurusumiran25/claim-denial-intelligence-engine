# Railway deployment and operations

## Current deployment status

The project owner has confirmed that the portfolio website is currently working on Railway. This guide documents the current hosting direction and safe operating practices; it does not assert an unverified public URL, service name, plan, region, or start command.

**Important:** do not create a replacement Railway project or change the existing service configuration just to match this document. Preserve the currently working deployment.

## Application components

- **Streamlit UI:** the portfolio-facing application, with seven pages and the offline project assistant.
- **FastAPI:** a separate API entry point for clients that need prediction, what-if and ranking endpoints. The Streamlit pages can load the committed `demo/` bundle locally and do not inherently require the API service.
- **Demo assets:** the committed `demo/` directory contains the smaller offline sample, model bundle and report data. The full CMS build artifact is not intended to be copied into a small hosted web service.

## Safe deployment maintenance

Before changing Railway:

1. Open the existing Railway project and identify the service currently serving the working website.
2. Record its current GitHub repository, branch, root directory, build method, start command, environment variables and health-check path.
3. Confirm the deployed commit and inspect the latest successful GitHub Actions run.
4. Make code changes on GitHub and wait for CI to pass.
5. Deploy only through the existing service's established deployment flow. Do not change the start command, Dockerfile, root directory or health check unless a verified failure requires it.
6. After deployment, open the public website and verify the Overview, Risk queue, Root causes, Model and drift, ROI simulator, Appeal copilot and Ask the Project pages.
7. If the service fails, use Railway's deployment logs and roll back to the last known-good deployment rather than repeatedly changing settings.

## Health and smoke checks

The API exposes `/health` for liveness and `/ready` for readiness, along with `/model`, `/predict`, `/whatif` and `/rank`. Confirm the actual configured Railway health-check path before changing it. The Streamlit application should be checked by loading its public root URL and navigating through its pages; do not assume an API health endpoint is also a valid Streamlit health check.

## Local run

From the repository root with Python 3.11+:

```bash
python -m pip install --upgrade pip
pip install -r requirements-dev.txt -r requirements-app.txt

# Streamlit UI
streamlit run app/streamlit_app.py

# Optional API in a second terminal
uvicorn src.serving.api:app --host 127.0.0.1 --port 8000
```

The UI normally opens at `http://localhost:8501`; API documentation is at `http://127.0.0.1:8000/docs`.

## Configuration and data cautions

- Keep secrets in Railway's environment-variable facility; never commit credentials.
- Do not upload real patient information or PHI to this portfolio application.
- Use the small committed `demo/` bundle for the hosted demo. Do not include the ~602 MB full-data build artifact in the web image.
- Feedback written to a local container filesystem may be ephemeral. Do not describe it as durable audit storage unless a persistent database has been configured and verified.
- Railway plan limits, sleeping behavior, pricing and quotas can change; check the current Railway project settings rather than relying on historical assumptions.

## Other hosting configuration

The repository retains legacy `render.yaml` configuration for reference. It is not the source of truth for the current Railway deployment. Streamlit Community Cloud instructions from earlier experiments are not the current deployment guide.

## Production limitations

This remains a synthetic portfolio demonstration. Denial labels are simulated, and CMS DE-SynPUF is synthetic. Real adjudicated-payer validation, security/privacy review, access control, durable audit logging, monitoring and operational governance are required before any real-world use.
