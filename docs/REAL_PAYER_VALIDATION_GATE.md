# Real payer validation and production-readiness gate

**Status:** BLOCKED — external data, approvals and prospective evidence are not available in this portfolio repository.
**Purpose:** define the minimum evidence required before anyone may describe this prototype as validated on real payer outcomes or use it in an operational workflow.

## Current boundary

The current model and app use public CMS DE-SynPUF synthetic claims, simulated denial labels, and simulated submission fields. Existing metrics describe performance against the simulator-generated target only. The app is a portfolio demonstration; no PHI or real payer claim data should be uploaded to it.

## Gate 0 — authorization and governance

- [ ] Written authorization from the data owner and payer/provider organization.
- [ ] Approved data-use agreement, permitted purpose, retention/deletion schedule and secondary-use restrictions.
- [ ] Privacy, security, legal and compliance review; HIPAA applicability determined by the responsible organization.
- [ ] Least-privilege access, encryption in transit and at rest, audit logs, secrets management and incident-response owner.
- [ ] Approved data environment; no PHI in this public demo, GitHub issues, logs or artifacts.
- [ ] Named clinical/revenue-cycle policy owner and model-risk approver.

## Gate 1 — dataset and label specification

- [ ] Adjudicated claim-level outcomes with final disposition, denial reason, payer/plan, service date, submission date, remittance/decision date and appeal/reversal outcomes.
- [ ] Documented handling of corrected claims, voids, duplicates, partial denials, reversals, resubmissions and multiple claim lines.
- [ ] Label definition and maturity window agreed with payer operations; unresolved claims excluded or separately represented.
- [ ] Data dictionary, provenance, row counts, duplicate rules, missingness and cohort exclusions signed off.
- [ ] Payer, product, provider and time coverage documented; no synthetic labels used as ground truth.

## Gate 2 — prediction-time and leakage controls

- [ ] Exact prediction timestamp defined (for example, pre-submission) and approved by workflow owners.
- [ ] Every feature proven available at that timestamp; post-submission, adjudication, appeal and remittance fields excluded.
- [ ] Historical features use only information available before the prediction timestamp, including realistic feedback delays.
- [ ] Payer-specific policy and coding version effective on the service/submission date is tracked.
- [ ] Temporal and payer-separated train/validation/test design is frozen before model selection.
- [ ] Leakage assertions and data-contract tests pass on the authorized dataset.

## Gate 3 — independent evaluation

- [ ] Compare against current operational baseline and simple transparent alternatives.
- [ ] Report ROC-AUC, PR-AUC, calibration, Brier score, confidence intervals and prevalence.
- [ ] Report precision/recall and denied-dollar capture at actual reviewer capacity and by payer/claim type.
- [ ] Measure subgroup performance with pre-agreed minimum sample sizes and uncertainty; do not over-interpret sparse cohorts.
- [ ] Test temporal stability and payer transfer separately; no pooled metric may conceal payer-specific failure.
- [ ] Independently reproduce the analysis and review model cards, code, data lineage and exclusions.

## Gate 4 — prospective shadow evaluation

- [ ] Run scores without influencing claim submission, payment, coverage or patient care.
- [ ] Measure reviewer workload, turnaround time, actionable-alert rate, correction rate, final denial rate, appeal/reversal outcomes and false-positive burden.
- [ ] Estimate economics using observed labor cost and observed intervention outcomes, not assumed fix rates.
- [ ] Define monitoring thresholds, alert routing, rollback, model versioning and retraining approval.
- [ ] Obtain documented sign-off from revenue-cycle operations, compliance, privacy/security and model-risk owners.

## Gate 5 — controlled operational consideration

- [ ] Human review and override are mandatory; no automated denial, coverage, care or payment decisions.
- [ ] Payer-specific policies have source provenance, effective dates, version, review owner and approval status.
- [ ] Role-based access, durable audit trail, data retention/deletion, incident response and service-level ownership are operational.
- [ ] Monitoring and feedback storage are durable and tested under restart/redeploy conditions.
- [ ] Final deployment risk assessment and go-live approval are documented.

## Required decision record

| Field | Required evidence |
|---|---|
| Dataset / payer / period | Approved dataset identifier and covered dates |
| Label owner | Named adjudication/business owner |
| Prediction timestamp | Approved feature cutoff |
| Evaluation design | Frozen temporal and payer-separated split |
| Independent reviewer | Named reviewer and signed report |
| Shadow period | Start/end date and sample size |
| Operational impact | Observed workload, outcomes and costs |
| Governance approvals | Privacy, security, compliance and model-risk decisions |
| Final decision | Reject / extend shadow / approve restricted use |

**Release rule:** Until all applicable gates are evidenced and signed off by the responsible organization, the project must remain labelled as a synthetic-data portfolio prototype. Passing repository CI, local tests or demo smoke tests does not satisfy these gates.
