# Portfolio Pack — Claim Denial Intelligence Engine

This pack is written for a portfolio walkthrough and interviews. Keep the synthetic-data caveat visible whenever quoting model results.

## Latest verification (28 Dec 2026)

- Latest CI run #288 passed all four jobs: tests/lint/format, Docker/API/model and Streamlit health smoke checks, DuckDB/dbt fixture integration, and browser screenshot plus walkthrough capture. [View CI #294](https://github.com/gurusumiran25/claim-denial-intelligence-engine/actions/runs/52343421213). CI #294 published the refreshed eight-PNG screenshot gallery permanently under `docs/assets/screenshots/`. [View CI #294](https://github.com/gurusumiran25/claim-denial-intelligence-engine/actions/runs/52343421213). The walkthrough video is a temporary Actions artifact.
- CI #249 also passed all four jobs. The ML and business-validation audit is documented in `docs/ml_business_validation_audit.md`.
- Full CMS DuckDB run #10 passed and uploaded a 602 MB artifact: 5,073,307 cleaned claims, 5,073,307 simulated labels and 5,073,307 dbt feature rows. Artifact expires 8 Jan 2027.
- Coverage semantics are now explicit: 55.87% unknown, 0.45% known inactive and 1.03% inactive among known-coverage claims. Unknown coverage is NULL and does not trigger the inactive-coverage denial rule.
- CMS currently exposes seven retrievable Sample 1 CSVs. The 2010 Sample 1 beneficiary file is unavailable; Sample 20 was not mixed into Sample 1.

## One-page product brief

### Problem
Revenue-cycle teams have limited pre-submission review capacity. A queue sorted only by denial probability can miss expensive claims, and reviewers need explanations and a defensible next action.

### Product
Claim Denial Intelligence Engine is a pre-submission decision-support prototype. It scores claim risk, ranks work by expected financial exposure, explains model drivers, tests corrective what-if changes, summarizes denial root causes, and drafts evidence-grounded appeal material.

### Users
- Revenue-cycle managers deciding where to spend limited review capacity.
- Claim analysts investigating risk drivers and root causes.
- Appeals staff preparing a first draft after verifying supporting records.

### Workflow
1. Load a claim or inspect the ranked risk queue.
2. Review probability, expected loss, risk band and feature drivers.
3. Test corrective what-if actions.
4. Use root-cause and ROI views to understand financial concentration.
5. Use the appeal copilot only after confirming evidence; it abstains when the facts or policy support are insufficient.
6. Ask the offline project assistant to retrieve explanations from the project's own documentation.

### Evidence from this prototype
- 5,073,307 cleaned claim rows from public CMS DE-SynPUF Sample 1 (full-data DuckDB build).
- LightGBM test ROC-AUC 0.783 and PR-AUC 0.497 on a chronological holdout.
- Expected-loss ranking captures about 90% of denied dollars in the top 10% of the test queue, compared with about 72% for probability-only ranking.
- 48 dbt tests, including leakage checks; GitHub Actions CI #294 passed all four jobs: Python lint/format/tests, Docker/API and Streamlit health smoke checks, DuckDB/dbt fixture integration, and automated screenshots plus captioned browser-video artifacts.

### Trust and limitations
Denial labels, filing lag and authorization status are simulated. DE-SynPUF is synthetic. Results show recovery of patterns in this simulator, not real-payer performance. Policy notes are summaries, and the appeal copilot is a drafting aid—not a submission system or legal/clinical authority. A human must verify current payer policy and all supporting records.

### Current delivery
FastAPI, a seven-page Streamlit application, offline policy retrieval, Docker packaging, GitHub Actions CI and automated Playwright screenshots. Latest CI #294 passed all four jobs after the README/gallery update. CI #294 separately passed the screenshot capture and permanent gallery publication; eight real browser screenshots are committed under `docs/assets/screenshots/`. The walkthrough video remains a temporary Actions artifact. See the README, model card and ML/business audit for methodology and limitations.

## Three-minute demo script

**0:00–0:25 — Set the context**
"This is a pre-submission claim review prototype. It uses public synthetic Medicare claims and simulated denial labels, so I am demonstrating the engineering and decision workflow—not claiming real payer accuracy."

**0:25–1:00 — Risk queue**
"Here the queue is ranked by expected loss, not probability alone. The aim is to prioritize the claims with the greatest financial exposure. I can open a claim, inspect its risk drivers and compare a what-if correction."

**1:00–1:25 — Root causes and ROI**
"The root-cause view separates denial volume from denied dollars. The ROI simulator makes review cost, review capacity and fix rate explicit assumptions rather than hiding them in a headline metric."

**1:25–1:55 — Model and drift**
"The model page reports chronological holdout metrics, calibration and drift. LightGBM reached 0.783 ROC-AUC and 0.497 PR-AUC on the synthetic-label test period. The important business comparison is 90% versus 72% of denied dollars in the top 10% when ranking by expected loss versus probability."

**1:55–2:25 — Appeal copilot**
"The appeal copilot uses an offline policy-note index and a rule playbook. It only includes arguments with retrieved policy support, and it requires the user to confirm evidence. If evidence is missing, it abstains rather than inventing a letter."

**2:25–2:45 — Ask the project**
"This final page retrieves passages from the README, model card, architecture, decision log and reports. It is deliberately extractive and source-linked rather than a free-form LLM that could invent project facts."

**2:45–3:00 — Engineering close**
"The repository includes time-based validation, dbt leakage tests, an API, Docker and CI. Latest CI #294 passed all four jobs. The full CMS DuckDB run #10 separately processed 5,073,307 claims, labels and feature rows. The code-side ML/business audit is complete; real-world use remains blocked on independent adjudicated-payer validation and payer-specific governance."

## Interview Q&A

### 1-minute explanation
"I built a claim-denial intelligence prototype that turns public synthetic Medicare claims into a leakage-aware modeling and decision-support workflow. It predicts simulated denial risk, ranks claims by expected financial exposure, explains drivers, tests what-if fixes, analyzes root causes and supports evidence-grounded appeal drafting. I focused on temporal validation, reproducibility, tests, API serving, Docker and CI. The key result is that expected-loss ranking captures about 90% of denied dollars in the top 10% of claims versus about 72% for probability ranking. The limitation is explicit: labels and some submission fields are simulated, so this is not evidence of real-payer performance."

### 5-minute topics
- **Why DE-SynPUF?** Public, large and claim-level; the project is transparent about its synthetic nature and the absence of adjudication outcomes.
- **Why simulate labels?** The public data does not provide the target. Versioned seeded rules create a reproducible method demonstration, with hidden effects and noise to avoid a trivial reverse mapping.
- **How did you avoid leakage?** Chronological splits; provider history uses a 90-day lookback ending 30 days before the claim; member history excludes the current day; reason codes and simulator internals are excluded from features; dbt tests verify the windows.
- **Why LightGBM?** It outperformed the logistic baseline on the chosen test metrics while supporting TreeSHAP explanations.
- **Why expected loss?** A limited review team should prioritize probability multiplied by claim amount, not probability alone.
- **Why no LLM by default?** Local TF-IDF and templates are reproducible, cheap and offline; evidence gaps trigger abstention.
- **What would change for production?** Real adjudication labels, payer-specific policies, independent evaluation, PHI controls, audit logging, monitoring, human workflow integration and formal validation.

### 10-minute deep dives
1. Data grain, SEGMENT handling, payment-amount caveats and synthetic fields.
2. Time split, leakage-safe provider history and dbt tests.
3. Baselines, calibration, ablation and oracle ceiling.
4. Expected-loss ranking, review-capacity assumptions and sensitivity.
5. Retrieval grounding, cite-or-abstain behavior and evaluation independence.
6. API validation, demo bundle, Docker, CI and operational limitations.

## Resume bullets

- Built an end-to-end healthcare claims analytics prototype on 5.07M cleaned CMS DE-SynPUF claims, covering ingestion, simulated-label generation, DuckDB/dbt feature engineering, modeling and decision support.
- Developed a leakage-aware LightGBM pipeline with chronological validation, provider-history features, SHAP explanations and calibration checks; achieved 0.783 ROC-AUC and 0.497 PR-AUC on a synthetic-label holdout.
- Implemented expected-loss claim prioritization that captured about 90% of simulated denied dollars in the top 10% of claims, versus about 72% for probability-only ranking under documented assumptions.
- Delivered FastAPI scoring endpoints, a multi-page Streamlit application, offline evidence-grounded appeal drafting, Docker packaging and GitHub Actions CI with passing test and container smoke-test jobs.

## LinkedIn project post

I built a Claim Denial Intelligence Engine: an end-to-end analytics prototype for prioritizing healthcare claims before submission.

The system combines:
- A leakage-aware feature pipeline with BigQuery and dbt
- Logistic regression and LightGBM model comparison
- SHAP-based explanations and calibration checks
- Expected-loss ranking to prioritize financial exposure
- Root-cause analysis, what-if scenarios and an evidence-grounded appeal copilot
- FastAPI, Streamlit, Docker and GitHub Actions CI

One result stood out: in the synthetic-label test set, ranking by expected loss captured about 90% of denied dollars in the top 10% of claims, compared with about 72% when ranking by probability alone.

Important caveat: the public DE-SynPUF data is synthetic, and denial labels plus some submission fields are simulated. These results demonstrate the workflow and methodology, not real-payer performance.

The biggest learning was that a useful analytics product needs more than a model: data quality, leakage controls, explainability, business assumptions, evidence and operational reliability all matter.

Repository: https://github.com/gurusumiran25/claim-denial-intelligence-engine

## Lessons learned

1. Profile raw data before deciding its grain. The carrier files were already claim-level with wide service-line columns.
2. Keep labels separate from features. Simulator internals and denial reason codes never belong in the model input.
3. Use time-based splits for workflows that predict future events.
4. Historical provider features need both a lookback window and a feedback lag.
5. Accuracy is not the business objective when reviewers have limited capacity; evaluate dollars captured at top-k.
6. Calibration, ranking quality and business value answer different questions.
7. A retrieval system should expose sources and abstain when evidence is weak.
8. CI must test the shipped container, not only the Python source environment.
9. Document assumptions beside metrics. A strong number without its data-generating process is misleading.
10. The largest remaining credibility improvement is independent validation on real adjudicated payer data, not adding a more complex model.


## Live deployment status — 28 Dec 2026

The project owner confirmed that the Railway deployment is working. Railway remains the active hosting target; this portfolio update does not modify service settings, trigger a redeployment or create additional services.

The local Docker/CI smoke checks independently verify that the packaged API and Streamlit application start and pass their health checks. A passing CI check is not a substitute for live production monitoring.

This is a portfolio deployment, not production healthcare validation. Denial labels remain simulated and CMS DE-SynPUF is synthetic. Real adjudicated-payer validation, security/privacy review, durable feedback storage, production monitoring and operational governance remain outside the verified scope.


## Reliability and governance update (28 Dec 2026)

- The main README contains a standalone revenue-cycle claim reviewer user story and acceptance journey.
- The Streamlit shell exposes the demo bundle creation date, sample/source row counts, manifest model version, loaded model-file fingerprint and feature count.
- Reviewer feedback uses SQLite by default (CSV remains supported for local compatibility). A hosted container still requires FEEDBACK_PATH to point to a persistent mounted volume; without one, feedback can be lost on replacement/redeploy. Reviewer verdicts are not adjudicated outcomes.
- The drift page is explicitly labelled retrospective analysis of the bundled synthetic sample, not live operational monitoring.
- The appeal copilot displays a versioned policy registry. The current Medicare FFS public-guidance summary set is demonstration-only, not payer-approved, has no effective date or approval authority, and prohibits automated claim submission. Human verification against the current payer policy and contract is required.
- A formal external validation protocol is documented in docs/REAL_PAYER_VALIDATION_GATE.md. Real payer validation remains blocked until authorized adjudicated data, governance approvals and prospective shadow evidence exist.

### Dataset-count reconciliation

The model card's training/evaluation cohort is 5,072,824 rows; its documented train/validation/test split sums to that count. The later full-data DuckDB/dbt run is reported as 5,073,307 rows, a difference of 483. The retained repository evidence does not prove the reason for the difference. These are therefore documented as distinct run/cohort counts, not a single reconciled dataset size. Do not quote 5,073,307 as the model's training cohort without a new run-level lineage artifact that reconciles the 483 rows.

### Verification status for this upgrade

The reliability/governance upgrade is verified by CI #273, which passed all four jobs on 28 Dec 2026: Ruff lint/format and 147 tests (3 skipped), Docker build and API/model plus Streamlit health smoke checks, DuckDB/dbt synthetic-fixture integration, and seven-page screenshots plus captioned demo recording. [View CI #273](https://github.com/gurusumiran25/claim-denial-intelligence-engine/actions/runs/52286245559). Railway configuration and services were not changed.
