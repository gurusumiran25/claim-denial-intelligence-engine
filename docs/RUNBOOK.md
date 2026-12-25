# Runbook

All commands run from the project root with the virtual environment active (prompt starts with `(.venv)`).

## One-time setup
Use Python 3.11 or newer (the code was tested on 3.12; Streamlit and recent scikit-learn need 3.11+).
```
py -3.12 -m venv ..\.venv-app
..\.venv-app\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt -r requirements-app.txt
```
Keep the older Python 3.10 environment (`..\.venv`) only for the BigQuery and dbt path, which also needs `pip install dbt-bigquery google-cloud-bigquery`.

## Run the app and API on the committed demo (no accounts needed)
```
streamlit run app/streamlit_app.py
uvicorn src.serving.api:app --port 8000
```
Or with Docker: `docker compose up --build` (app on 8501, API on 8000).

## Rebuild everything from the raw files
1. Put the 7 retrievable DE-SynPUF Sample 1 CSV files in `data/raw/desynpuf/` (see `docs/data_sources.md`). The 2010 Sample 1 beneficiary file is currently unavailable from CMS; do not substitute the Sample 20 file. Claims for a year without a matching beneficiary-year record must retain unknown coverage (`NULL`), not be classified as inactive.
2. `python -m ingestion.build_claims_unified` builds `data/processed/claims_unified.parquet`.
3. `python -m simulator.label_claims` builds `data/processed/claim_labels.parquet`.
4. Features: use either the BigQuery path (`python -m ingestion.export_for_bigquery`, `bq load` three tables, `dbt build`, `python -m src.training.export_features`) or the local DuckDB path below.
5. `python -m src.training.train --drop "dx_group,drg_code"` trains the model and writes `models/` and `reports/`.
6. `python -m src.analysis.root_cause`, then `python -m src.rag.evaluate`.
7. `python -m src.serving.make_demo_bundle` refreshes `demo/`.

## Checks
`ruff format .`, `ruff check .` and `python -m pytest -q` must pass before every commit. CI runs the same checks and builds the Docker image when `demo/` exists.

## Troubleshooting
| Symptom | Fix |
|---|---|
| Prompt has no `(.venv)` or `ModuleNotFoundError` | Activate the environment: `..\.venv\Scripts\activate` |
| `No demo data found` in the app | Run `python -m src.serving.make_demo_bundle`, or set `APP_DATA_DIR` |
| API says `model_not_loaded` | Train first, or point `MODELS_DIR` at a folder with `lgbm_denial.txt` and `feature_spec.json` |
| BigQuery table not found | Sandbox tables expire after 60 days; reload with `bq load --replace` or use the local path |
| `gcloud` or `bq` not recognized | Close and reopen the terminal or VS Code after installing the Cloud CLI |
| Port 8501 busy | `streamlit run app/streamlit_app.py --server.port 8502` |
| Docker image fails on LightGBM | The Dockerfile installs `libgomp1`; rebuild without cache |


## Local DuckDB feature path (ADR-014)

This runs the existing dbt models and their SQL tests against DuckDB, without BigQuery credentials.

1. Use the Python 3.11+ project environment and install the optional adapter:
   `pip install -r requirements-duckdb.txt`
2. Ensure the cleaned Parquet files exist at `data/processed/claims_unified.parquet` and `data/processed/claim_labels.parquet`, and the available 2008 and 2009 beneficiary CSVs are in `data/raw/desynpuf/`. The unavailable 2010 beneficiary year remains unknown for coverage.
3. From the repository root, run:
   `python -m scripts.run_local_duckdb`
4. The runner exports source Parquet files to `data/local/parquet/`, loads `claims_dw` tables into `data/local/claims.duckdb`, and invokes `dbt build` with the DuckDB profile. It prints feature row counts and the train/valid/test split counts.
5. To reuse already-exported Parquet files, pass `--skip-export`. To choose another database location, pass `--db-path path/to/file.duckdb`.

The local runner uses the same dbt models and data tests as the BigQuery path. The DuckDB adapter/profile is parsed in CI; a full 5M-row local build still depends on the user having the source Parquet/CSV files locally.

## Automated full-data CMS Sample 1 build (GitHub Actions)

The repository includes a manually triggered workflow at **Actions → Full CMS DE-SynPUF DuckDB Build → Run workflow**. It downloads the seven currently retrievable Sample 1 ZIPs from the CMS download hosts, validates and extracts their CSVs into the gitignored raw-data directory, builds the unified claims and deterministic simulated denial labels, then runs the same DuckDB/dbt feature pipeline described above.

The run can take several hours and depends on GitHub-hosted runner disk and memory limits. It uploads a 14-day artifact containing the build manifest, processed Parquet files, and DuckDB database. A successful run is the evidence required before marking the full-data path as verified; the regular CI DuckDB fixture tests do not substitute for it.

The source data are CMS DE-SynPUF synthetic public-use files, not real beneficiary claims and not suitable for estimating real-world payer denial performance. See [CMS Sample 1 downloads](https://www.cms.gov/data-research/statistics-trends-and-reports/medicare-claims-synthetic-public-use-files/cms-2008-2010-data-entrepreneurs-synthetic-public-use-file-de-synpuf/de10-sample-1).
