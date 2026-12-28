# Agile Delivery Plan — Claim Denial Intelligence Engine

> **Portfolio documentation note:** This is a reconstructed Jira-style backlog and proposed Scrum delivery plan for explaining the project in interviews. It is not a claim that a live Jira board, formal Scrum ceremonies, or historical sprint records were used.

## Product goal

Demonstrate an explainable claims-denial intelligence workflow that transforms public synthetic claims data into prioritized review insights, financial exposure estimates, model explanations and evidence-aware appeal drafts.

## Business analysis deliverables

- Business problem, objectives, scope, assumptions, constraints and stakeholder perspectives.
- Current-state and proposed-state process descriptions.
- Functional and non-functional requirements with priorities.
- User stories with testable acceptance criteria.
- Requirements Traceability Matrix (RTM) linking requirements to implementation and verification evidence.
- UAT scenarios for dashboard workflows, model outputs, API readiness and evidence-gated appeal drafting.

## Jira-style epic structure

| Epic key | Epic | Example stories |
|---|---|---|
| CDE-EPIC-01 | Data foundation | CDE-101 ingest and clean CMS synthetic claims; CDE-102 preserve unknown coverage separately from inactive coverage |
| CDE-EPIC-02 | Feature engineering | CDE-201 create time-aware features and prevent target leakage |
| CDE-EPIC-03 | Predictive modeling | CDE-301 generate claim-level risk estimates; CDE-302 publish held-out model metrics |
| CDE-EPIC-04 | Explainability and prioritization | CDE-401 rank by expected loss; CDE-402 show SHAP drivers; CDE-403 support hypothetical what-if analysis |
| CDE-EPIC-05 | Analytics and ROI | CDE-501 show denial trends/root causes; CDE-502 compare review strategies in an ROI simulator |
| CDE-EPIC-06 | Appeal support | CDE-601 gate appeal drafts on declared evidence and cite-or-abstain behavior |
| CDE-EPIC-07 | Serving and delivery | CDE-701 expose API and dashboard; CDE-702 package with Docker and automated CI |
| CDE-EPIC-08 | Knowledge assistant | CDE-801 answer project questions from documentation with source references |

## Proposed four-sprint sequence

| Sprint | Goal | Candidate scope | Sprint outcome |
|---|---|---|---|
| 1 — Data foundation | Establish reproducible, quality-checked claims data | CDE-101, CDE-102 | Cleaned data artifact and data-quality checks |
| 2 — Modeling | Build leakage-aware features and evaluate models | CDE-201, CDE-301, CDE-302 | Chronological evaluation and model card |
| 3 — Decision support | Deliver prioritization and business insights | CDE-401, CDE-402, CDE-403, CDE-501, CDE-502 | Risk queue, explanations, what-if, root-cause and ROI views |
| 4 — Productization | Complete appeal support, API/UI, CI and documentation | CDE-601, CDE-701, CDE-702, CDE-801 | Deployable demo, automated checks and documented limitations |

## Scrum events and working agreements

- **Sprint Planning:** select backlog items against a sprint goal and confirm acceptance criteria.
- **Daily Scrum:** brief progress and blocker check when working as a team.
- **Sprint Review:** demonstrate completed functionality and collect feedback.
- **Sprint Retrospective:** identify improvements for the next iteration.
- **Definition of Done:** implementation committed, relevant tests pass, documentation updated, output reviewed and limitations recorded.

For a solo portfolio project, these roles and events are a recommended delivery framework; do not describe them as actual team ceremonies unless they were conducted.

## Example acceptance criteria

**CDE-401 — Expected-loss prioritization**
1. Each eligible claim has a predicted denial probability and claim amount.
2. Expected loss is calculated as probability multiplied by claim amount.
3. Queue sorting and filters update the displayed claims.
4. The UI labels the value as an estimate, not a guaranteed loss.

**CDE-601 — Evidence-gated appeal draft**
1. The user must declare available supporting evidence.
2. If required evidence is absent, the copilot abstains and explains why.
3. A generated draft uses only declared evidence and available policy notes.
4. The output includes a human verification checklist and is not submitted automatically.

## Requirements traceability and UAT

Requirements are mapped to evidence such as pipeline tests, dbt tests, the model card, Streamlit pages, FastAPI endpoints and GitHub Actions. UAT should cover the overview, risk filters, expected-loss calculation, SHAP explanations, what-if scenarios, root-cause views, ROI assumptions, appeal evidence gating, API readiness and offline project Q&A.

## Important project limitation

The project uses public CMS DE-SynPUF synthetic claims and simulated denial labels. Model metrics and business scenarios are demonstrative only and must not be represented as validated real-payer performance or realized operational savings.

## User story examples in standard format

The following examples make the user value explicit; the existing Jira-style story IDs and acceptance criteria remain the planning references.

- **CDE-101 — Claims data foundation:** As a revenue-cycle analyst, I want cleaned claim records with documented missing-value handling so that I can review a consistent dataset without confusing unknown coverage with inactive coverage.
- **CDE-301 — Denial-risk prediction:** As a claims operations manager, I want a claim-level denial-risk estimate so that I can prioritize records for human review.
- **CDE-401 — Expected-loss prioritization:** As a claims reviewer, I want claims ranked by estimated expected loss so that I can focus attention on financially material cases.
- **CDE-601 — Evidence-gated appeal drafting:** As an appeal specialist, I want draft generation to use only declared supporting evidence so that unsupported assertions are not introduced into an appeal.
- **CDE-701 — Operational access:** As a reviewer, I want the dashboard and API to expose the same documented risk and explanation outputs so that I can inspect results through the supported interfaces.

Each story should be refined with the relevant acceptance criteria, dependencies and verification evidence before being selected for a sprint.
