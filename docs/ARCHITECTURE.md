# Architecture

## Data flow

```mermaid
flowchart LR
    A[CMS DE-SynPUF Sample 1<br/>7 public files] --> B[build_claims_unified.py<br/>clean, one row per claim]
    B --> C[claims_unified.parquet<br/>5.07M claims]
    C --> D[label_claims.py<br/>simulated denials + submission fields]
    D --> E[claim_labels.parquet]
    C --> F[(BigQuery claims_dw)]
    E --> F
    BY[bene_year.parquet] --> F
    F --> G[dbt: staging, intermediate, marts<br/>48 tests incl. leakage checks]
    G --> H[fct_claim_features<br/>21 candidate features, target, time split]\n    H --> H2[Model feature selection<br/>19 deployed features; dx_group and drg_code excluded]\n    H2 --> I[train.py<br/>baselines, LightGBM, SHAP, ROI]\n    I --> J[models/ and reports/]
    H --> I[train.py<br/>baselines, LightGBM, SHAP, ROI]
    I --> J[models/ and reports/]
    C --> K[root_cause.py]
    E --> K
    J --> L[make_demo_bundle.py]
    K --> L
    L --> M[demo/<br/>sample, model, report tables]
    M --> N[FastAPI service<br/>predict, whatif, rank]
    M --> O[Streamlit app<br/>7 pages]
    P[knowledge/<br/>policy notes + playbook] --> Q[Appeal copilot<br/>offline retrieval]
    Q --> O
    R[Project documentation] --> S[Ask the Project<br/>offline TF-IDF retrieval]
    S --> O
```

## Components

| Part | Where | What it does |
|---|---|---|
| Cleaning | `ingestion/build_claims_unified.py` | Drops SEGMENT 2 rows, claims outside 2008 to 2010 and non-positive amounts (ADR-008); derives coverage from the beneficiary files |
| Simulated labels | `simulator/` | Versioned rules plus provider effects and noise, calibrated to a 10% denial rate (ADR-001, ADR-009) |
| Features | `dbt_project/` | Leakage-safe history windows, smoothed provider rate, time split (ADR-011, ADR-012) |
| Model | `src/training/` | Logistic regression baseline, LightGBM, calibration check, TreeSHAP, review-queue ROI |
| Root cause | `src/analysis/root_cause.py` | Reasons by count and dollars, owners, provider concentration and excess denials |
| Appeal copilot | `src/rag/`, `knowledge/` | Playbook picks the route, TF-IDF finds policy notes, cite or abstain (ADR-015) |
| API | `src/serving/api.py` | `/predict`, `/whatif`, `/rank`, `/health`, `/model` with input validation and a model version in every answer |
| App | `app/` | Overview, risk queue with what-if and feedback, root causes, model and drift, ROI simulator, appeal copilot, Ask the Project |
| Project assistant | `src/project_assistant.py`, `app/pages/7_Project_assistant.py` | Local TF-IDF retrieval over project Markdown with source sections and cite-or-abstain; no LLM or network dependency |
| Monitoring | `src/monitoring/drift.py` | PSI, monthly calibration gap, retrain triggers |

| Local warehouse option | `scripts/run_local_duckdb.py`, `dbt_project/profiles_duckdb/` | Loads local Parquet sources into DuckDB and runs the same dbt models/tests without cloud credentials (ADR-014) |\n\n## Design choices that matter
- **Time-based validation.** Train on 2008 to 2009, validate on early 2010, test on late 2010. No shuffling.
- **No leakage by construction.** Reason codes and simulator internals never enter the feature table; history windows exclude the current day and respect a 30-day feedback lag; dbt tests recompute them the slow way on a sample.
- **Honest ceiling.** The simulator's true probability gives an upper bound (ROC-AUC 0.842 on the test period); the model reaches about 89% of its PR-AUC.
- **Rank by expected loss.** Probability times amount catches 90% of denied dollars in the top 10% of claims, against 72% when ranking by probability alone.
- **Offline first.** Nothing needed to run the demo can expire: no API key, no cloud account, no live database. The API and app read the committed `demo/` folder.

## Local execution target\n\nThe dbt project has both the BigQuery target and a DuckDB profile. The local runner loads the same three source tables into a local DuckDB file and invokes the unchanged dbt models and tests. The adapter/profile is validated by a separate CI parse job; a full-data DuckDB build requires the original local Parquet and beneficiary CSV inputs.\n\n## What changes with real payer data
- Real adjudication outcomes replace the simulator; the label and the data-quality checks need to be re-validated first.
- Protected health information needs access control, audit logging, encryption and a data-use agreement. None of that is modelled here because the data is synthetic.
- Monitoring thresholds should be recalibrated on real volumes, and a feedback loop would feed reviewer verdicts back into retraining.
- Payer-specific contract terms replace the general Medicare policy summaries in the knowledge base.

## Scaling notes (not built)
Scheduled retraining with an orchestrator, a feature store for the provider history features, request-level logging, and a model registry with canary rollout would come next in a production setting.
