# Claim Denial Intelligence Engine

![CI](https://github.com/gurusumiran25/claim-denial-intelligence-engine/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-see%20LICENSE-lightgrey)

**A pre-submission claim-risk and revenue-cycle decision-support system.** It predicts denial risk, ranks claims by expected financial exposure, explains the drivers, explores corrective what-if actions, identifies denial patterns, and drafts evidence-grounded appeal content with a strict cite-or-abstain rule.

> **Data and evaluation disclaimer:** This project uses public CMS DE-SynPUF synthetic claims and simulated denial labels. It contains no real patient records or employer data. Metrics demonstrate recovery of patterns encoded by the simulator; they are not evidence of real-payer performance or clinical validity.

## Product walkthrough

The Streamlit application has seven pages:

1. **Overview** — model, portfolio and operational summary.
2. **Risk queue** — prioritized claims, expected loss, explanations and corrective what-if analysis.
3. **Root causes** — denial reason and dollar concentration analysis.
4. **Model and drift** — validation metrics, calibration, feature drivers and drift monitoring.
5. **ROI simulator** — review-capacity and expected-value scenarios.
6. **Appeal copilot** — policy-note retrieval, evidence checks and guarded draft generation.
7. **Ask the project** — offline TF-IDF retrieval over project documentation, with source sections and cite-or-abstain behavior.

The FastAPI service exposes `/health`, `/ready`, `/model`, `/predict`, `/whatif` and `/rank`. The committed `demo/` bundle supports an offline-first local demo without cloud credentials or API keys. The Ask the Project page searches the repository's Markdown documentation locally and does not require an LLM or network access.

## Results

Evaluation uses a chronological split: train on 2008–2009, validate on the first half of 2010, and test on the second half of 2010.

| Test metric | Logistic regression | LightGBM |
|---|---:|---:|
| ROC-AUC | 0.759 | **0.783** |
| PR-AUC | 0.418 | **0.497** |
| Recall in top 10% | 0.494 | **0.521** |
| Brier score | 0.0690 | **0.0626** |

**Business-oriented ranking:** reviewing the top 10% by expected loss captures about **90% of denied dollars**, compared with about **72%** when ranking by denial probability alone. This result is specific to the simulated labels, the test sample and the stated review/fix assumptions.

![ROC and precision-recall curves](reports/figures/roc_pr.png)
![Calibration curve](reports/figures/calibration.png)
![SHAP feature importance](reports/figures/shap_bar.png)

Additional evaluation and methodology:
- [Model card](docs/model_card.md)
- [Full model report](reports/model_report.md)
- [Root-cause and EDA findings](docs/eda_findings.md)
- [RAG evaluation](reports/rag_eval.md)

## Architecture

```mermaid
flowchart LR
    A[CMS DE-SynPUF] --> B[Python cleaning and labels]
    B --> C[BigQuery warehouse]
    C --> D[dbt staging, features and marts]
    D --> E[Leakage-safe feature table]
    E --> F[Logistic baseline and LightGBM]
    F --> G[SHAP, calibration and ROI]
    G --> H[Demo bundle]
    H --> I[FastAPI]
    H --> J[Streamlit]
    K[Policy notes and playbook] --> L[Offline retrieval and cite-or-abstain]
    L --> J
```

Key engineering choices:
- Time-based train/validation/test split; no random shuffling.
- Historical provider features use a 30-day feedback lag.
- dbt tests include leakage checks and reconciliation assertions.
- Expected-loss ranking prioritizes dollars at risk, not probability alone.
- The appeal copilot abstains when required supporting evidence is missing.
- Docker packages the offline demo; GitHub Actions runs lint, format, tests, a container smoke test, DuckDB/dbt fixture integration, and automated Playwright screenshots.

See [architecture](docs/ARCHITECTURE.md), [decision log](docs/decisions.md), [data dictionary](docs/data_dictionary.md), [runbook](docs/RUNBOOK.md) and the [portfolio pack](docs/PORTFOLIO_PACK.md).

## Quick start

Requirements: Python 3.11+ and (optionally) Docker.

```bash
git clone https://github.com/gurusumiran25/claim-denial-intelligence-engine.git
cd claim-denial-intelligence-engine

python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements-dev.txt -r requirements-app.txt

# Terminal 1: Streamlit UI
streamlit run app/streamlit_app.py

# Terminal 2: API
uvicorn src.serving.api:app --host 127.0.0.1 --port 8000
```

Open the Streamlit URL shown in the terminal (normally http://localhost:8501). API docs are at http://127.0.0.1:8000/docs.

### Docker

```bash
docker compose up --build
```

The UI is exposed on port 8501 and the API on port 8000. To run the container benchmark smoke test locally:

```bash
docker build -t claim-denial-engine .
docker run --rm claim-denial-engine python -m src.serving.benchmark --out /tmp/benchmark.md
```

### Developer checks

```bash
ruff check .
ruff format --check .
python -m pytest -q
```

To capture the seven-page Streamlit walkthrough locally, install Playwright and Chromium, then run `python scripts/capture_app_screenshots.py`. To record a silent, captioned browser walkthrough, run `python scripts/record_app_demo.py`; it writes `artifacts/demo/claim-denial-engine-walkthrough.webm`. GitHub Actions runs both automatically and uploads the screenshot and video artifacts.

See [RUNBOOK.md](docs/RUNBOOK.md) for rebuilding the data and model pipeline, including the optional local DuckDB/dbt target, environment setup and troubleshooting.

## Repository map

| Path | Purpose |
|---|---|
| `ingestion/` | CMS data cleaning and warehouse export |
| `simulator/` | Versioned simulated denial-label rules |
| `dbt_project/` | Staging, feature and mart models with tests |
| `src/training/` | Feature export, model training and evaluation |
| `src/analysis/` | Root-cause and financial concentration analysis |
| `src/rag/` | Offline policy retrieval, evidence checks and appeal drafting |
| `src/project_assistant.py` | Evidence-first Q&A over the project's Markdown documentation |
| `scripts/run_local_duckdb.py` | Load local Parquet sources and build the dbt feature layer on DuckDB |
| `src/serving/` | FastAPI, demo bundle and API benchmark |
| `src/monitoring/` | Drift and monitoring logic |
| `app/` | Seven-page Streamlit application, including Ask the Project |
| `demo/` | Small committed offline sample and model bundle |
| `docs/` | Architecture, decisions, model card, data dictionary, runbook and portfolio pack |
| `reports/` | Evaluation tables, figures and generated findings |


## Project Documentation

Use these repository-hosted documents for technical review and interview preparation:

| Document | What it covers |
|---|---|
| [Agile delivery plan](docs/AGILE_DELIVERY_PLAN.md) | Jira-style epics and stories, proposed four-sprint plan, Scrum events, acceptance criteria, RTM and UAT |
| [Portfolio pack](docs/PORTFOLIO_PACK.md) | Project overview and portfolio/interview context |
| [Architecture](docs/ARCHITECTURE.md) | End-to-end system architecture and data flow |
| [Model card](docs/model_card.md) | Model purpose, evaluation approach, metrics and limitations |
| [Data dictionary](docs/data_dictionary.md) | Dataset fields and feature definitions |
| [Runbook](docs/RUNBOOK.md) | Setup, pipeline execution and troubleshooting |
| [Deployment guide](docs/DEPLOYMENT.md) | Railway deployment notes, service boundaries, health checks and safe update procedure |

**Recruiter presentation (PPTX) and Business Requirements Document (BRD):** These prepared files are not currently committed in the GitHub repository, so they are intentionally not linked here rather than adding links that would fail. Once the two binary files are uploaded into `docs/`, add their repository links to this table.

## Business Analysis, Agile & Scrum

This project is documented using a Business Analyst delivery approach: business problem and scope, current-state/proposed-state process, prioritized functional and non-functional requirements, user stories, acceptance criteria, a Requirements Traceability Matrix (RTM) and UAT scenarios.

A Jira-style backlog is organized into epics for data foundation, feature engineering, predictive modeling, explainability and prioritization, analytics and ROI, appeal support, serving and delivery, and the offline knowledge assistant. A proposed four-sprint plan moves from data foundation to modeling, decision support and productization. Suggested Scrum events include Sprint Planning, Daily Scrum, Sprint Review and Sprint Retrospective, with a Definition of Done covering committed code, passing tests, updated documentation and recorded limitations.

**Transparency note:** The Jira-style keys and sprint plan are reconstructed portfolio artifacts for interview discussion. They do not imply that a live Jira board or formal Scrum ceremonies were historically used. See the [Agile delivery plan](docs/AGILE_DELIVERY_PLAN.md).


## Limitations and responsible use

- Denial outcomes, filing lag and authorization fields are simulated. The model must not be represented as validated against real payer adjudications.
- CMS DE-SynPUF is synthetic and does not reproduce all real billing workflows, payer policies or provider behavior.
- Policy notes are summaries for a demonstration. A qualified revenue-cycle professional must verify current payer rules and source documents before use.
- The copilot is a drafting aid, not an autonomous appeal submitter. It should not invent clinical facts or citations and must abstain when evidence is insufficient.
- This is not a production healthcare system. Real PHI would require appropriate legal basis, access controls, encryption, audit trails, security review, validation and operational governance.
- The demo sample is intentionally smaller than the full cleaned dataset.

## Project status

The core data pipeline, modeling, API, seven-page Streamlit application, offline appeal copilot, Docker packaging and automated demo deliverables are implemented. Full CMS DuckDB run #10 built **5,073,307 cleaned claims, 5,073,307 simulated labels and 5,073,307 dbt feature rows**; the ~602 MB artifact expires 8 Jan 2027. This full-data ETL count is distinct from the model-card training/evaluation cohort of **5,072,824 claims** and its documented chronological split; do not treat these as competing counts from the same run. The model uses **19 deployed features**; 21 candidate features were evaluated before diagnosis group and DRG were removed. CI #142 passed on 27 Dec 2026, including Ruff, pytest, Docker/API smoke test, DuckDB/dbt fixture integration and screenshot/video generation. The project owner has confirmed the portfolio website is currently working on Railway. No deployment settings or live services were changed as part of this documentation update. The Project Assistant documentation-indexing issue was fixed by including README.md and docs/ in the Docker image; the owner confirmed the deployed assistant works after the fix. Denial labels remain simulated; independent validation on real adjudicated payer claims is required before any real-world performance claim. See [project log](docs/PROJECT_LOG.md), [deployment guide](docs/DEPLOYMENT.md) and [portfolio pack](docs/PORTFOLIO_PACK.md).

## License and author

See [LICENSE](LICENSE).

**M. Guru Sumiran** · [GitHub](https://github.com/gurusumiran25) · [LinkedIn](https://linkedin.com/in/m-guru-sumiran-2a3a6a291)


## Deployment

The portfolio website is currently hosted on Railway (confirmed by the project owner). The app can also run locally from `app/streamlit_app.py`; the FastAPI service is available separately for API consumers. Keep the existing Railway service configuration as the deployment source of truth: do not recreate services, change start commands, or redeploy solely to follow this README. For the current service layout, health checks and a cautious update procedure, see the [deployment guide](docs/DEPLOYMENT.md). The legacy `render.yaml` is retained for reference only.
