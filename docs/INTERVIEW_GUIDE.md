# Interview Guide — Claim Denial Intelligence Engine

**Purpose:** Help explain this independent portfolio project clearly in entry-level data, analytics and applied-ML interviews.

> **Positioning rule:** Describe this as a self-directed portfolio project. Do not present it as employer work, a deployed payer product, or evidence of real-world healthcare model performance. The CMS DE-SynPUF data is synthetic and denial labels are simulated.

## 60-second project explanation

"I independently built a Claim Denial Intelligence Engine as a healthcare revenue-cycle analytics portfolio project. The goal is to demonstrate how a team could prioritize claims for pre-submission review when reviewer capacity is limited.

The pipeline processes public CMS DE-SynPUF claims, creates explicitly simulated denial labels, builds features with Python, SQL and dbt, and compares logistic regression with LightGBM using a chronological train, validation and test split. The application then ranks claims by expected financial exposure, explains risk drivers with SHAP, supports what-if analysis, and includes root-cause, ROI and evidence-grounded appeal workflows.

I packaged the application with FastAPI, Streamlit and Docker, and added GitHub Actions checks for tests, container smoke tests, DuckDB/dbt integration and automated UI screenshots.

On the synthetic-label test set, LightGBM achieved 0.783 ROC-AUC and 0.497 PR-AUC. Expected-loss ranking captured about 90% of simulated denied dollars in the top 10% of claims, compared with about 72% for probability-only ranking. Those are simulator-specific results, not real payer performance. Real adjudicated data and independent validation would be required before any operational use."

## 30-second version

"I built an end-to-end healthcare claims analytics prototype using public synthetic CMS claims and simulated denial labels. It combines a leakage-aware dbt feature pipeline, logistic regression and LightGBM, SHAP explanations, expected-loss prioritization, a FastAPI service and a Streamlit dashboard. I also built an offline evidence-grounded appeal copilot and automated CI. The main learning was connecting model evaluation to a business workflow while being transparent that synthetic-label results are not real payer validation."

## Resume bullets

Use only the bullets you can confidently explain and demonstrate:

- Independently developed an end-to-end healthcare claims analytics portfolio prototype using 5.07M cleaned CMS DE-SynPUF claim rows, with versioned simulated denial labels and a DuckDB/dbt feature pipeline.
- Built and evaluated logistic-regression and LightGBM models using chronological train/validation/test splits, leakage checks, calibration and SHAP explainability; LightGBM achieved 0.783 ROC-AUC and 0.497 PR-AUC against simulated labels.
- Implemented expected-loss prioritization that captured approximately 90% of simulated denied dollars in the top 10% of the test queue versus approximately 72% for probability-only ranking, under the project's test-set assumptions.
- Delivered a seven-page Streamlit application, FastAPI scoring endpoints, offline evidence-grounded appeal drafting, Docker packaging and GitHub Actions CI with automated tests and smoke checks.

**Resume note:** Keep the phrase "portfolio project" in the project heading or description. Do not imply 5.07M real patient records; the source is synthetic DE-SynPUF data.

## Interview questions and answer outlines

### 1. What problem does the project solve?
Revenue-cycle teams may have more claims to review than available reviewer capacity. A probability-only queue can overlook expensive claims. The prototype explores ranking by expected loss, while exposing risk drivers and possible corrective actions.

### 2. Why did you use CMS DE-SynPUF?
It provides a public, claim-level dataset for demonstrating a reproducible data and modeling workflow. It is synthetic and does not provide real adjudicated denial outcomes, so a simulator was created and clearly documented for the target.

### 3. How did you avoid data leakage?
I used chronological train, validation and test periods; fitted categorical vocabularies on training data; used validation data for early stopping and calibration; reserved the later test period for final metrics; excluded simulator internals and denial-reason fields from model features; and added dbt leakage assertions.

### 4. Why compare logistic regression with LightGBM?
Logistic regression provides a simpler baseline. LightGBM can capture nonlinearities and interactions in tabular features. I compared them on the same temporal evaluation design rather than choosing a complex model without a baseline.

### 5. Why use PR-AUC as well as ROC-AUC?
Denials are a minority outcome in this simulated dataset. PR-AUC focuses on precision and recall for the positive class and helps assess performance when positive examples are less common. ROC-AUC gives a broader ranking view; neither metric alone proves business value.

### 6. What does expected loss mean?
The queue score is predicted denial probability multiplied by claim amount. It is a prioritization proxy for financial exposure, not a guaranteed loss estimate or a claim-level adjudication decision.

### 7. How do you explain model predictions?
The project uses TreeSHAP with the trained LightGBM model to show feature contributions. These explanations describe the model's behavior in this synthetic experiment; they do not establish causality.

### 8. Why did you build an appeal copilot without a paid LLM?
The goal was a free, offline and reproducible workflow. It retrieves local policy/playbook passages and applies evidence checks. It abstains when support is missing rather than inventing facts. It is a drafting aid, not a legal authority or submission system.

### 9. What does CI verify?
GitHub Actions runs lint and formatting checks, pytest, Docker build and API/Streamlit smoke checks, a DuckDB/dbt build on synthetic fixtures, and Playwright screenshot/demo capture. Passing CI verifies those automated checks; it does not certify production behavior.

### 10. What are the biggest limitations?
The source data is synthetic, labels and some claim-submission fields are simulated, the test period is historical, and operational ROI assumptions are not measured. The system has not been validated against real payer adjudications or approved for patient-level decisions.

### 11. What would you do before real-world deployment?
Work with authorized payer data owners; define the prediction timestamp; build payer-separated temporal holdouts; validate calibration, subgroup performance and dollar-weighted capture; run prospective shadow evaluation; measure reviewer time and actual intervention outcomes; and complete privacy, security, compliance and operational reviews.

### 12. What was the hardest engineering lesson?
A model score is only one part of a decision-support product. Data quality, temporal leakage, reproducibility, evidence, operational assumptions, API behavior, packaging and automated verification all need to work together.

## Live walkthrough order

1. Start with the Overview and explain the business problem and synthetic-data caveat.
2. Open Risk Queue and explain probability versus expected loss.
3. Inspect one claim's drivers and a what-if scenario.
4. Show Root Causes and ROI, distinguishing observed dataset calculations from assumed intervention economics.
5. Show Model and Drift, including chronological metrics and calibration.
6. Demonstrate Appeal Copilot's evidence requirement and abstention behavior.
7. Finish with Ask the Project, showing retrieved documentation evidence.
8. Close with the architecture, CI workflow and limitations.

## Questions to ask the interviewer

- How does the team define and measure success for an entry-level analyst or data role in the first 90 days?
- What data-quality, validation or reporting problems would this role work on most often?
- How are code reviews, testing and stakeholder feedback handled in the team?

## Final preparation checklist

- [ ] Explain the project in 60 seconds without reading.
- [ ] Be able to explain one feature, one leakage check and one model metric.
- [ ] Explain why labels are simulated and what that means for the results.
- [ ] Demonstrate one claim-risk explanation and one evidence-abstention example.
- [ ] Know the difference between expected financial exposure and realized savings.
- [ ] State clearly which parts are independent portfolio work and which are not real-world validation.
