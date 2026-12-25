# Render deployment

The repository includes a Render Blueprint at `render.yaml`. It defines two Docker web services:

- **claim-denial-engine-app** — Streamlit UI, checked at `/_stcore/health`.
- **claim-denial-engine-api** — FastAPI, checked at `/ready` (returns 503 until the model bundle loads).

## Deploy

1. Sign in to [Render](https://render.com/).
2. Open the [Blueprint dashboard](https://dashboard.render.com/blueprints).
3. Choose **New Blueprint Instance** and connect this GitHub repository.
4. Select the `main` branch and review the two services from `render.yaml`.
5. Choose **Apply** / **Deploy Blueprint** and wait for both services to finish their first build.
6. Open the Streamlit service URL. Open the API service URL followed by `/docs` to inspect the API.

## Runtime configuration

Both services use the repository Dockerfile and the bundled offline demo model under `/app/demo/model`. The app and API are intentionally separate web services so each receives its own Render-provided `PORT`.

No API key or external data connection is required for the bundled demonstration. Do not upload real patient data to this demo deployment.

## Important limitations

- Render account authorization and deployment approval must be completed by the repository owner; a GitHub commit cannot create or authorize a Render service.
- Free web services may sleep when idle and can have limited memory and CPU. The bundled model and dependencies may exceed free-instance resource limits; if a build, startup, or health check fails, inspect the Render service logs and select a larger instance if needed.
- The API liveness endpoint `/health` confirms that the process responds; Render uses `/ready` as its health check and receives 503 until the model bundle loads. Verify `/model` and a test prediction after deployment.
- The project uses simulated denial labels and synthetic claims. It is a portfolio demonstration, not a clinically or operationally validated payer decision system.
- Local container feedback files are ephemeral on free instances. Do not treat them as durable audit records.

## Post-deployment verification

- Streamlit: `https://<app-service>/` and `https://<app-service>/_stcore/health`.
- API: `https://<api-service>/health`, `/ready`, `/model`, and `/docs`.
- Submit a synthetic test request to `POST /predict` using the request schema in the API documentation.
- Confirm both services report healthy in the Render dashboard; the API should only pass its readiness check after loading the model.
