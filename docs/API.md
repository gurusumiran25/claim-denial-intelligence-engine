# API

Start it locally (the model comes from `models/`, then `demo/model/`, or `MODELS_DIR`):

```
uvicorn src.serving.api:app --port 8000
```

Interactive documentation: http://localhost:8000/docs

Every response includes `model_version`, and every HTTP response has an `X-Process-Time-ms` header. Labels are simulated, so scores demonstrate the method and not a real payer.

| Method and path | Purpose |
|---|---|
| `GET /health` | `ok` with model version, or `model_not_loaded` |
| `GET /model` | Model version, feature list, training denial rate, risk band definitions |
| `POST /predict` | Probability, risk band and expected loss for one claim; add `"explain": true` for the top drivers |
| `POST /whatif` | The claim re-scored with each applicable fix (authorization, filing earlier, procedure code, coverage, shorter claim) |
| `POST /rank` | Up to 5,000 claims ranked by expected loss, with the review queue marked |

Risk bands are multiples of the training denial rate: high is 3 times or more, medium is 1.2 times or more.

## Example (PowerShell)

```powershell
$body = @{
  claim_id = "A1"
  explain  = $true
  features = @{
    claim_type = "outpatient"; amount = 250; n_lines = 2; claim_month = 5
    age_at_claim = 74; sex = "1"; days_to_file = 120
    auth_required = 1; auth_on_file = 0
    provider_denial_rate_smoothed = 0.10
  }
} | ConvertTo-Json -Depth 5
Invoke-RestMethod -Uri http://localhost:8000/predict -Method Post -Body $body -ContentType "application/json"
```

## Validation and errors
- Wrong types, out-of-range values, unknown claim types and unknown field names return `422` with the reason.
- `/rank` rejects duplicate `claim_id` values with `422`.
- If no model is found the service still starts; `/health` says `model_not_loaded` and scoring endpoints return `503`.

## Latency
Run `python -m src.serving.benchmark` to measure single predictions and batch ranking on your machine; the result is written to `reports/api_benchmark.md`.
