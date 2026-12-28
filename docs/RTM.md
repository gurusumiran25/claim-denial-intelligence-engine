# Requirements Traceability Matrix (RTM) — Claim Denial Intelligence Engine

This RTM maps the BRD requirements to the available implementation areas and verification evidence. “Implemented evidence” refers to repository artifacts or automated checks; it does not imply real-payer validation.

| Requirement | Implementation / evidence location | Verification approach | Status / caveat |
|---|---|---|---|
| CDE-BR-01 Clean source data and missing-value semantics | `ingestion/`, `docs/data_dictionary.md`, `docs/data_sources.md` | Ingestion tests, data-quality and coverage regression tests | Implemented for the documented synthetic source; inspect current run evidence before quoting |
| CDE-BR-02 Versioned simulated labels | `simulator/`, `docs/label_report.txt` | Label-rule tests and generated label report | Implemented; labels are simulated |
| CDE-BR-03 Time-aware, leakage-controlled features | `dbt_project/`, `src/training/`, dbt tests | Feature tests, temporal review and leakage checks | Implemented in prototype; not proof of external validity |
| CDE-BR-04 Chronological model evaluation | `reports/model_report.md`, `docs/model_card.md` | Re-run evaluation and inspect holdout metrics | Reported for synthetic labels |
| CDE-BR-05 Expected-loss ranking | `src/`, risk-queue UI and model/business audit | Unit tests and manual calculation spot-check | Implemented; estimate depends on simulated probability and claim amount |
| CDE-BR-06 Drivers and what-if comparisons | SHAP analysis and Streamlit risk/driver views | UI smoke/screenshot checks and scenario tests | Implemented as model explanation/scenario, not causal advice |
| CDE-BR-07 Root-cause and ROI exploration | Streamlit root-cause and ROI pages; `docs/eda_findings.md` | UI checks and assumption review | Demonstration analysis; ROI is assumption-based |
| CDE-BR-08 Evidence-gated appeal drafting | `src/rag/`, `docs/appeal_examples/` | Evidence-present/absent tests and cite-or-abstain review | Implemented offline; policy registry is demo-only, not payer-approved |
| CDE-BR-09 API, dashboard and automated checks | `src/serving/`, `app/`, `.github/workflows/` | API smoke, UI capture and CI test jobs | Implemented; deployment/security readiness must be assessed separately |
| CDE-BR-10 Human oversight and limitation disclosure | README, model card, validation gate and appeal workflow | Documentation review and manual UAT | Documented; no autonomous claim edit or appeal submission |

## UAT scenarios
1. Open the risk queue and verify claims are ranked by expected loss.
2. Select a claim and inspect risk, amount, risk band and model drivers.
3. Apply a supported what-if scenario and confirm the original claim data is not mutated.
4. Review root-cause and ROI views and identify their assumptions.
5. Attempt appeal drafting without required evidence and confirm abstention.
6. Provide the declared evidence inputs and inspect the resulting draft and citations.
7. Call API readiness and prediction endpoints using documented sample inputs.
8. Confirm the UI and documentation disclose synthetic labels and non-payer validation.

## Traceability gaps / release gates
- No real payer dataset or payer-approved denial labels are present.
- The policy registry is demonstration-only; legal/compliance review is not represented.
- Production identity, authorization, privacy controls, monitoring and operational ownership require separate assessment.
- Any claimed business savings or denial reduction requires prospective, independently reviewed validation.

**Status convention:** Implemented = repository evidence exists; Partial = only a subset or demo path exists; Not evidenced = no supporting artifact located. This RTM should be updated when implementation or test evidence changes.
