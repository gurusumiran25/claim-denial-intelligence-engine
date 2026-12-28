# Project Log: Claim Denial Intelligence Engine

Running record of what was built, what was found, what was decided and what went wrong. It is the single source for the final documentation pack. Updated at every milestone.

- **Owner:** M Guru Sumiran
- **Repo:** github.com/gurusumiran25/claim-denial-intelligence-engine
- **Started:** 24 Oct 2026
- **Last updated:** 28 Dec 2026
- **Overall progress:** core implementation and launch documentation substantially complete; see the current status table below.

## 1. Status

**Current delivery state (28 Dec 2026):** full CMS Sample 1 DuckDB build #10 remains verified: 5,073,307 cleaned claims, 5,073,307 simulated labels and 5,073,307 dbt feature rows. Latest completed baseline CI #250 passed all four jobs (Python lint/format/tests, Docker/API and Streamlit health smoke checks, DuckDB/dbt fixture integration, screenshots and captioned demo recording). The ML/business-validation audit is complete and documented in `docs/ml_business_validation_audit.md`. Coverage is nullable: 55.87% unknown, 0.45% known inactive, and 1.03% inactive among known-coverage claims. Unknown coverage is not treated as inactive. Real adjudicated-payer validation, privacy/security review and production governance remain external prerequisites; no real-payer performance or production-readiness claim is made.

| Phase | Status |
|---|---|
| Week 1: repo, CI, data download and profiling, data dictionary, dataset and grain decisions | Done (Synthea deferred, ADR-006) |
| Week 2: modeling table, simulated labels, BigQuery load, EDA | Done: 10 EDA queries run, findings written |
| Week 3: dbt feature layer (leakage-safe features) | Done |
| Week 4: baselines, LightGBM, calibration, SHAP, ROI | Done |
| Week 5: RAG appeal copilot, root-cause analysis | Done |
| Week 6: API, seven-page Streamlit app, Docker, CI and packaging | Done (local deployment/demo verified through CI; no public hosting claimed) |
| Week 7: documentation, project assistant, local DuckDB option and portfolio prep | Done for portfolio scope; full-data DuckDB run, automated screenshots/demo, ML/business audit and final documentation verified |

## 2. Timeline

| Date | What happened |
|---|---|
| 24 Oct 2026 | Plan written. Repo created and scaffold pushed. CI green. DE-SynPUF Sample 1 downloaded (7 files) after the first carrier download attempts failed in Chrome. |
| 24 Oct to 3 Nov | Raw files profiled. `SEGMENT` 2 rows investigated. Data dictionary v3. ADR-001 to ADR-008. `claims_unified` built. Denial simulator v0.1, then v0.2. |
| 3 Nov 2026 | Full build and label run on real data. BigQuery sandbox project and dataset `claims_dw` created. Three tables loaded and verified. 10 EDA queries run on BigQuery. |

## 3. Key numbers

**Raw data (DE-SynPUF Sample 1)**
- Beneficiary files: 116,352 (2008), 114,538 (2009), 112,754 (2010) rows
- Inpatient 66,773 rows, outpatient 790,790 rows, carrier 4,741,335 rows (two files)
- Total claim rows 5,598,898; unique CLM_ID 5,587,855; no CLM_ID overlap across claim types

**Modeling table `claims_unified` (ADR-008)**
- Removed: 11,321 SEGMENT 2 rows, 536 claims starting before 2008, 2,616 negative amounts, 511,601 zero amounts
- Kept: 5,072,824 claims (inpatient 64,276; outpatient 746,779; carrier 4,261,769)
- `coverage_active` false for 0.8% (40,084); every member found in that year's beneficiary file

**Labels (rules v0.2, calibrated to a 10% target)**
- Overall denial rate 9.99%; carrier 9.14%, inpatient 13.78%, outpatient 14.51%
- Reasons: CO-16 30.3%, CO-29 24.0%, CO-197 12.6%, CO-11 8.3%, CO-4 8.3%, CO-27 6.1%, CO-50 5.9%, CO-97 4.7%, CO-18 about 0
- Dollars denied: 17.8% of $1,259.0M ($224.2M)
- Oracle ROC-AUC 0.850; oracle top-10% precision 0.566, recall 0.567 (upper bound for any model)

**Warehouse**
- BigQuery dataset `claims_dw` (US, sandbox): `claims_unified`, `claim_labels`, `bene_year`
- Verified: join returns 5,072,824 rows; denial rates match the label report

**Code quality (verified 24 Dec 2026):** GitHub Actions run #66 passed 84 pytest tests (3 skipped), Ruff lint/format checks, Docker build/API smoke test, and a DuckDB/dbt integration job that exercised source loading and a full dbt build on synthetic fixtures.

## 4. Findings so far

### 4.1 Data findings
1. Carrier claims are one row per claim with up to 13 service lines in wide columns; no row aggregation needed (corrected an earlier assumption, ADR-002 correction).
2. `SEGMENT` 2 rows (68 inpatient, 11,253 outpatient) all have null dates, differ from the matching `SEGMENT` 1 row in provider and diagnosis, and have much larger amounts. They are dropped, not merged (ADR-008).
3. Facility claims start as early as Nov 2007, but beneficiary files cover only 2008 to 2010; 536 claims fell outside the window.
4. Amounts: negatives (reversals), 3% to 10% zeros, rounded values, and facility maximums equal to the 99th percentile (looks capped).
5. Procedure fields differ by file: inpatient HCPCS is 100% null (ICD-9 procedure 42.7% null, DRG complete); outpatient ICD-9 procedure is 100% null (HCPCS 18.3% null).
6. Carrier has no facility ID; `TAX_NUM_1` gives about 20 claims per provider on average versus about 8 for the physician NPI.
7. Codes are ICD-9 and HCPCS; dates are integers (YYYYMMDD).
8. Claim volume drops sharply in the second half of 2010.

### 4.2 Labeling findings
1. Rules v0.1 left CO-16 at 50.6% of denials (baseline noise) and the duplicate rule never fired.
2. v0.2 added two observable rules from real data patterns (missing procedure code, 6+ service lines), strengthened observable effects by about 30%, tightened the duplicate key, and calibrated `base_logit` to a target rate. CO-16 fell to 30.3%; oracle ROC-AUC is 0.850.
3. The duplicate rule still fires on only 5 claims; left in place and excluded from analysis (ADR-009 result).

### 4.3 EDA findings (Week 2)
See `docs/eda_findings.md` (9 findings). Headlines:
- Outpatient loses the most dollars (28.7% of its dollars denied).
- Three reasons explain 66.8% of denied claims; by dollars CO-197 (35.4%) and CO-50 (18.0%) rank higher.
- Late filing is a cliff at 90 days (66.7% vs about 7.8%); missing authorization gives 66.3% vs 8.1%.
- Risk is concentrated in the top amount decile and in claims with 6+ lines.
- Provider rates vary (p10 5.9% to p90 15.5%), but sampling noise needs smoothing.
- Claims with inactive coverage are denied 76.6% of the time.

## 5. Decisions index

| ADR | Decision | Status |
|---|---|---|
| 001 | Denial labels are simulated | Accepted |
| 002 | Claim-level grain (carrier correction added) | Accepted |
| 003 | Time-based validation | Accepted |
| 004 | LightGBM as main model, logistic regression baseline | Accepted |
| 005 | Business metrics: PR-AUC, recall and dollars at top-k | Accepted |
| 006 | DE-SynPUF Sample 1 only; Synthea deferred | Accepted |
| 007 | One row per claim; ID, provider and amount rules | Accepted |
| 008 | Modeling population filters | Accepted |
| 009 | Synthesized submission fields; calibrated labels; rules v0.2 and result | Accepted |
| 010 | Load cleaned tables into BigQuery, not raw CSVs | Accepted |
| 011 | Time split: train 2008 to 2009, validate H1 2010, test H2 2010 | Proposed |

## 6. Problems hit and how they were fixed (lessons)

| Problem | Fix | Lesson |
|---|---|---|
| Virtual environment was created in the outer folder and every new terminal opened without it | Activate with `..\.venv\Scripts\activate`; open VS Code on the inner project folder | Check the prompt for `(.venv)` and the folder name before running anything |
| `ModuleNotFoundError: pandas` | The venv was not active | Same as above |
| Carrier files failed to download in Chrome | Retried one at a time | Large downloads fail silently; verify file sizes |
| An early assumption that carrier files needed line-to-claim aggregation | Profiling showed one row per claim in wide format | Profile before designing; log corrections in the decision log |
| Label rules v0.1: CO-16 at 50.6%, duplicate rule dead | Added observable rules, calibrated base rate, reported oracle ceiling | Report the achievable ceiling and trigger counts after every simulation change |
| `gcloud` not found in terminals opened before install; commands typed into the init prompt | Restart VS Code; run commands only at a normal prompt | New installs reach only new windows |
| Parquet nanosecond timestamps risk loading badly into BigQuery | Export script converts to DATE | Match types to the warehouse |
| BigQuery sandbox: tables expire after 60 days; no DML or streaming | Reload with `bq load --replace` if needed | Check platform limits before designing |

## 7. Open items, risks and assumptions

- **Realistic expectations:** the oracle ceiling is 0.85 ROC-AUC. A real model on observable features will score lower (my guess: high 0.7s to low 0.8s); to be measured in Week 4.
- **Simulated pipeline:** all label-driven results must be presented as pattern recovery, not payer behavior (ADR-001).
- **Time drift:** denial rate and volume change by year; confirm cause with a mix-by-month query.
- **Provider feature:** needs smoothing and a fallback for providers with no history.
- **BigQuery expiry:** tables created 3 Nov 2026 expire after 60 days; the project is due earlier, but keep the `bq load` commands handy.
- **Still open:** the local DuckDB/dbt feature path promised by ADR-014; a recorded demo/video and final screenshots; independent validation on real adjudicated payer data for any real-world performance claim.

## 8. Metrics tracker (fill in as results arrive)

| Metric | Baseline (logistic) | LightGBM | Notes |
|---|---|---|---|
| ROC-AUC (test, H2 2010) | | | oracle ceiling 0.850 |
| PR-AUC (test) | | | |
| Recall at top 10% | | | oracle 0.567 |
| Precision at top 10% | | | oracle 0.566 |
| Dollars protected at top 10% | | | |
| Calibration (Brier / curve) | | | |

| RAG metric | Value |
|---|---|
| Retrieval hit rate | |
| Groundedness rate | |
| Hallucinated policy cases | |

## 9. Interview talking points so far

- **Why simulate labels?** Public claims data has no adjudication outcome. A versioned, seeded, calibrated simulator is transparent and reproducible, and I report the ceiling so scores are interpretable.
- **How did you keep it honest?** Hidden rules, provider effects and noise inside the simulator; leakage columns (`p_denial_true`, `denial_rule_id`) separated into the label table; README states the labels are simulated.
- **What did the data teach you?** SEGMENT 2 rows, wide carrier format, capped amounts, and zero-paid claims; each led to a logged decision.
- **How did you iterate?** Rules v0.1 produced a dominant generic reason and a dead rule; I measured it, fixed it, and added a ceiling metric.
- **Why a warehouse?** Features and marts are built in SQL (BigQuery, dbt) and joined to labels by `claim_id`; the sandbox limits shaped what to load.
- **Why a leakage-safe provider feature?** Rolling history windows that exclude the current day, smoothed for small samples.

## 10. Final documentation pack (delivered at the end of the project)

1. Final README (problem, architecture diagram, results, limitations, how to run)
2. Architecture and data lineage document
3. Data dictionary (final) and decision log (final)
4. EDA findings and feature documentation
5. Model card and evaluation report (baseline vs LightGBM, calibration, SHAP, ROI)
6. RAG evaluation report
7. Runbook (setup, load, train, serve, deploy)
8. Demo script and 3-minute video outline
9. Resume bullets, LinkedIn post, interview Q&A (2, 5 and 10 minute versions)
10. Lessons learned

## 11. How this log is maintained

At each milestone the log gets an appended block (a short entry for the findings, numbers and decisions of that step). Everything in the repo's `docs/` folder is the source of truth.

## Update 8 Nov 2026: Weeks 3 and 4
- **Week 3 (dbt):** the feature table `fct_claim_features` is built in BigQuery with 21 leakage-safe features; split counts match ADR-011 exactly. Bugs fixed on the way: numeric accepted-values tests needed `quote: false` on BigQuery, and one claim with a null provider is mapped to UNKNOWN.
- **Week 4 (model):** LightGBM beats logistic regression and the constant baselines, reaches about 89% of the oracle's PR-AUC and 94% of its recall at 10%, is stable from validation to test, and is well calibrated. Expected-loss ranking catches 90% of denied dollars in the top 10% (74% by probability). See `docs/model_card.md` and `reports/model_report.md`.
- **Lessons:** isotonic calibration created ties and lowered PR-AUC, so Platt scaling is used. MLflow was skipped in favor of `reports/run_log.csv` to avoid dependency conflicts with dbt.
- **Progress:** about 55%. Next: Week 5 (root-cause analysis and the RAG appeal copilot).

## Update 9 Nov 2026: final model
- Ablation without the diagnosis group and DRG features scored the same or slightly better (ROC-AUC 0.7828 vs 0.7819, PR-AUC 0.4967 vs 0.4960), so the final LightGBM uses 19 features (ADR-013). Full-feature report kept as `reports/model_report_full_features.md`.
- A bug found on the way: the command-line `--drop` option was read but not passed to the training function, so the first "ablation" silently ran the full model. A test now runs the real command-line entry point.
- Progress: about 62%. Next: Week 5 (root-cause analysis and the offline appeal copilot).
- Correction (9 Nov 2026): the 74% quoted above for probability ranking at a 10% review share was the 21-feature model; the final 19-feature model gives 72%. See `docs/model_card.md`.

## Update 12 Nov 2026: Week 5 (root cause and appeal copilot)
- **Root cause (real run, 506,661 denied claims, $224.2M):** by count CO-16 30.3%, CO-29 24.0%, CO-197 12.6%; by dollars CO-197 35.4%, CO-50 18.0%, CO-29 15.2% (top three hold 68.6% of dollars). CO-50 and CO-197 average about $1,360 and $1,240 per denied claim against about $190 for CO-16, so manual appeal effort belongs on the high-dollar reasons and the high-volume low-dollar reasons are for upstream automation.
- **Preventable vs correctable:** about 75% of denied dollars are preventable before submission (authorization, late filing, missing data, procedure code, eligibility) and about 25% correctable afterwards (documentation, diagnosis mismatch, bundling). By owner: front desk 35.4%, clinical documentation 18.0%, registration 16.5%, billing office 15.2%, coding 14.9%.
- **Provider concentration:** among 101,623 providers with a denial, the top 1% hold 57.1% of denied dollars, the top 5% 80.6%, the top 10% 86.7%. This is driven mainly by volume and claim value, but several top providers also run well above the 10% average (for example 21.2% on 3,709 claims), so a ranking by excess denials is the better outreach list.
- **Route by default playbook:** 70.2% of denied dollars appealable in principle (an upper bound, since evidence must be supplied by a person), 26.3% corrected claim, 3.5% no appeal.
- **Copilot:** 20 sourced policy notes, 9 reasons in the playbook, 30 hand-written evaluation cases (`reports/rag_eval.md`). The cases share an author with the playbook, so they check the design, not an independent benchmark (ADR-015).
- **Progress:** about 77%. Next: Week 6 (API, app, Docker, deploy).


## Update 24 Dec 2026: Week 6 verification and Week 7 launch work
- **CI repaired and verified:** the workflow's Docker job condition was moved from a job-level `hashFiles()` expression to step-level conditions. The container smoke test exposed a missing `httpx2` runtime dependency; it was added to `requirements-app.txt`. GitHub Actions runs #22 and #23 completed with both `test` and `docker` jobs green, including pytest, Ruff, Docker build and container benchmark smoke test.
- **README published:** product description, metrics, architecture, quick start, limitations and repository map are documented.
- **Ask the Project added:** `src/project_assistant.py` indexes the README, architecture, API, runbook, model card, decisions and evaluation reports using local TF-IDF. Streamlit page `app/pages/7_Project_assistant.py` exposes source-labelled passages and abstains when no evidence clears the relevance threshold. It intentionally does not use an LLM or invent a generated answer.
- **Portfolio pack added:** `docs/PORTFOLIO_PACK.md` includes the one-page product brief, 3-minute demo script, interview Q&A, resume bullets, LinkedIn post and lessons learned.
- **Architecture and README updated** to describe seven app pages and the new assistant.
- **Current outstanding work:** run and verify a full local DuckDB build against the original Parquet/CSV inputs; capture final screenshots and record the demo. Independent real-payer validation is outside this synthetic-data project and is a prerequisite for any real-world performance claim.

- **DuckDB path implemented:** added optional `dbt-duckdb` requirements, a local profile, a runner that stages Parquet inputs into DuckDB and invokes the unchanged dbt models/tests, plus a dedicated CI parse job. The adapter/profile parse is pending CI; the full 5M-row DuckDB build is not yet executed because the raw source files are not committed.
- **Cleanup:** removed an accidental terminal-output artifact from the repository root.


## Update 24 Dec 2026: final CI verification and portfolio correction
- **Latest CI run #52:** success on commit `e79c46c86539e5923c198649048d25263297cd14`. All three jobs passed: `test` (Ruff check, Ruff format check, **84 pytest tests**), `docker` (image build and API smoke test), and `duckdb-parse` (optional adapter install and dbt profile/project parse).
- **DuckDB scope clarification:** CI validates adapter/profile parsing only. It does not execute the full local DuckDB transformation against the original multi-million-row inputs. That end-to-end local build remains unverified because the raw inputs are local and excluded from Git.
- **Portfolio pack corrected:** replaced the stale 79-test note and six-page app description with the verified 84-test result and seven-page app count.
- **Still outstanding:** run the full local DuckDB build using the original source data, capture final application screenshots, and record the demo walkthrough. These are packaging/verification tasks; real adjudicated payer data and independent validation remain a separate prerequisite for any operational claim.


## Update 24 Dec 2026: CI run #66 fully green
- Fixed Ruff formatting in `tests/test_local_duckdb_dbt_build.py` and committed as `357f4c8` (`fix: format synthetic DuckDB dbt integration test`).
- GitHub Actions run #66 completed successfully: all three jobs (`test`, `docker`, `duckdb-parse`) passed.
- Test job: Ruff lint and format checks passed; pytest reported **84 passed, 3 skipped, 4 warnings**. The warnings include LightGBM's deprecated `eval_set` argument; they did not fail the run.
- Docker job: image build and API smoke test passed.
- DuckDB job: optional adapter/profile validation passed and the runner exercised source loading plus a full dbt build using synthetic fixtures. This is not yet a full-data build on the original multi-million-row local source files.
- Current remaining project-owned delivery tasks: run the full local DuckDB build with original Parquet/CSV inputs, capture final app screenshots, and record the walkthrough. Real adjudicated-payer validation remains a separate prerequisite for real-world performance claims.


## Update 24 Dec 2026: CI run #79 and screenshot automation verified
- **Latest CI run #79:** success on commit `3c95b11`. All four jobs passed: `test`, `docker`, `duckdb-parse`, and `screenshots`.
- **Test job:** Ruff lint and format checks passed; pytest reported **84 passed, 3 skipped, 4 warnings**.
- **Docker job:** image build and API smoke test passed.
- **DuckDB job:** adapter/profile validation passed and the integration tests loaded synthetic fixtures and completed a full dbt build. This does not replace the full-data local build against the original multi-million-row inputs.
- **Screenshot workflow:** Playwright launched the Streamlit app, captured the seven-page walkthrough, and uploaded the `claim-denial-engine-screenshots` artifact. GitHub reports an artifact size of approximately 683 KB and a 30-day retention period.
- **Screenshot bug fixed:** Streamlit navigation links were already absolute URLs; the capture script now resolves them with `urllib.parse.urljoin` instead of concatenating the base URL twice.
- **Current remaining project-owned delivery tasks:** run the full local DuckDB build with the original Parquet/CSV inputs and record the walkthrough. Real adjudicated-payer validation remains a separate prerequisite for real-world performance claims.


## Update 24 Dec 2026: automated demo video recorded and verified
- **Latest CI run #85:** success on commit `eecb6c4`. All four jobs passed: `test`, `docker`, `duckdb-parse`, and `screenshots`.
- **Automated screen recording:** added `scripts/record_app_demo.py`. Playwright records the app pages in a browser video, with on-screen captions and a persistent synthetic-data disclaimer. The recording is silent (no voice narration).
- **Artifacts uploaded successfully:**
  - `claim-denial-engine-screenshots` — approximately 683 KB.
  - `claim-denial-engine-demo-video` — approximately 23.9 MB.
  - Both are retained by GitHub Actions for 30 days and can be downloaded from run #85.
- **Verification:** the recording step and both artifact-upload steps completed successfully. This is an automated visual walkthrough, not a narrated presentation.
- **Remaining project-owned work:** full-data local DuckDB build against the original Parquet/CSV source files. Narration can be added later if a spoken portfolio video is preferred. Independent adjudicated-payer validation remains a separate prerequisite for real-world performance claims.


## Update 25 Dec 2026: full CMS Sample 1 DuckDB build verified
- CI run #96 passed all four jobs on commit `a090d29`: 84 pytest passed, 3 skipped; Ruff lint/format, Docker build/API smoke test, DuckDB/dbt fixture integration, screenshot capture and silent captioned walkthrough passed.
- Full CMS workflow run #6 completed successfully. Its manifest reports **5,073,307** rows in `claims_unified`, **5,073,307** simulated labels and **5,073,307** dbt feature rows. Split counts: train 3,844,016; valid 808,694; test 420,597. A 606,079,715-byte artifact was uploaded with the manifest, Parquet files and DuckDB database (expires 8 Jan 2027).
- The artifact's raw-file manifest confirms seven retrievable Sample 1 CSVs: beneficiary files for 2008 and 2009, inpatient/outpatient, carrier 1A/1B and PDE. The 2010 Sample 1 beneficiary file is unavailable; the CMS page points to Sample 20, which is deliberately excluded.
- Code review found that the missing beneficiary-year case was described as unknown but was encoded as `coverage_active = false`. This could mislabel unavailable evidence as inactive coverage. Fixed ingestion to preserve missing beneficiary-year coverage as nullable/unknown and added a regression test for a missing 2010 beneficiary file.
- Follow-up CI runs #97–#99 and full-data run #7 were triggered by the correction and documentation updates. Their final results are pending at this log entry.
- Synthetic labels and DE-SynPUF's synthetic nature remain material limitations. Independent validation on adjudicated payer claims is required before any real-world performance claim.


## 9. Full-data DuckDB milestone — 25 Dec 2026

- Full CMS DE-SynPUF Sample 1 DuckDB build #10 passed on commit `8810480`: [GitHub Actions run](https://github.com/gurusumiran25/claim-denial-intelligence-engine/actions/runs/51776388517).
- Latest CI #107 passed on commit `f9c4f49`: 87 passed, 3 skipped; Ruff lint/format, Docker/API smoke, DuckDB/dbt fixture integration, screenshots and walkthrough jobs passed: [GitHub Actions run](https://github.com/gurusumiran25/claim-denial-intelligence-engine/actions/runs/51776392033).
- Full data counts: 5,600,068 raw rows; 5,073,307 kept claims; 5,073,307 simulated labels; 5,073,307 dbt feature rows.
- Coverage semantics: 55.87% unknown, 0.45% known inactive; inactive among known coverage is 1.03%. Missing beneficiary-year evidence remains NULL and cannot trigger the inactive-coverage denial rule.
- Artifact: 602,050,576 bytes (~602 MB), artifact ID `17844669963`, expires 8 Jan 2027.
- Correction history: nullable coverage was propagated through ingestion, simulator rule triggering, simulator reporting and dbt schema tests. Regression tests assert unknown coverage does not trigger inactive coverage and reporting handles all-unknown input.
- CMS source constraint remains: seven retrievable Sample 1 files; the 2010 Sample 1 beneficiary file is unavailable and Sample 20 was not substituted.


## 10. Render deployment and Project Assistant verification — 25 Dec 2026

- Both Render services were deployed from the GitHub repository and confirmed **Live** by the project owner:
  - Streamlit: https://claim-denial-engine-app.onrender.com
  - FastAPI: https://claim-denial-engine-api.onrender.com
- Startup command issue was resolved by using Python module invocation in the Render service start commands. The successful Streamlit deployment log showed Uvicorn starting on the Render-provided port and Streamlit reporting that the app was live. FastAPI's Render dashboard showed the service Live on commit `ea60263`.
- A live Project Assistant error was traced to missing documentation in the Docker image: `README.md` was not copied and `.dockerignore` excluded `docs/`. The Dockerfile now copies both sources and `.dockerignore` permits docs in the build context.
- The fix was verified by CI #122 on commit `594c707`: test, screenshots/demo recording, DuckDB/dbt fixture integration, and Docker build/API smoke-test jobs all passed. CI #121 failed on the intermediate commit before the `.dockerignore` correction; CI #122 is the succeeding verification.
- The project owner subsequently refreshed and tested the deployed Project Assistant and confirmed that it works.
- Remaining limitations: the denial labels are simulated and the CMS DE-SynPUF source is synthetic. Real adjudicated-payer validation, security/privacy review, production-grade persistence/monitoring and operational governance remain future requirements before real-world use.


## Update 28 Dec 2026: ML/business audit and final readiness checkpoint

- Added `docs/ml_business_validation_audit.md` after reviewing the training split, feature preparation, dbt feature windows, simulator leakage columns, evaluation metrics, calibration and expected-loss/ROI calculations.
- Audit finding: the checked training path uses chronological train/validation/test data; category levels are learned on training rows; early stopping and Platt calibration use validation; test metrics and SHAP examples use the held-out test split; dbt feature construction excludes simulator internals and denial reason codes. No code change was warranted by the reviewed evidence.
- Clarified that the top-10% expected-loss dollar-capture and net-benefit figures are retrospective synthetic-label results. Review cost ($10/claim) and fix rate (50%) are assumptions, not measured operational outcomes.
- Refreshed the README and portfolio pack to link the audit and reflect the current CI verification rather than stale run numbers.
- CI #243 and #244 both passed all four jobs. CI #244 verified Ruff lint/format and pytest, Docker build plus API/model smoke and Streamlit health, DuckDB/dbt synthetic-fixture integration, and automated screenshots plus captioned demo recording. [Run #244](https://github.com/gurusumiran25/claim-denial-intelligence-engine/actions/runs/52276601330).
- Project-side portfolio delivery is complete. External gates remain: independent validation on authorized real adjudicated-payer data, privacy/security review, payer-specific governance and prospective operational evaluation. Railway was not changed during this checkpoint.


## 10. Reliability and governance upgrade — 28 Dec 2026

- Added a visible data/model provenance panel in the Streamlit sidebar using the demo manifest and loaded model fingerprint.
- Changed reviewer feedback default storage to SQLite while retaining CSV compatibility. Hosted durability remains conditional on an explicitly mounted persistent volume configured with FEEDBACK_PATH.
- Clarified that feedback verdict summaries are not adjudicated model precision and that the bundled drift analysis is retrospective, not live production monitoring.
- Added a versioned policy registry for the offline appeal knowledge base. It is demonstration-only, not payer-approved, and explicitly prohibits automated claim submission.
- Added tests for SQLite feedback behavior and policy registry safeguards.
- Added docs/REAL_PAYER_VALIDATION_GATE.md with data authorization, label definition, prediction-time leakage, independent evaluation, prospective shadow testing and governance sign-off requirements.
- Reconciled documentation language: the model evaluation cohort is 5,072,824 rows; the later full-data DuckDB/dbt run is reported as 5,073,307 rows. The 483-row difference is unresolved in retained artifacts and must not be silently merged or described as the same cohort.
- Railway was not modified. CI #273 passed after the reliability/governance upgrade, covering Ruff lint/format, 147 tests (3 skipped), Docker/API/model and Streamlit health smoke checks, DuckDB/dbt synthetic-fixture integration, and screenshot/demo generation. [Run #273](https://github.com/gurusumiran25/claim-denial-intelligence-engine/actions/runs/52286245559).

## 11. Remaining external blockers

Real payer validation, privacy/security review, payer policy approval, prospective shadow evaluation, and production monitoring remain blocked on an authorized partner/data environment and named organizational approvers. Repository code and documentation cannot independently satisfy those external requirements.
