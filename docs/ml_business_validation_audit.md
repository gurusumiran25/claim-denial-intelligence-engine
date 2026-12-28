# ML and business-validation audit

**Audit date:** 2026-12-28  
**Repository:** `gurusumiran25/claim-denial-intelligence-engine`  
**Scope:** model training, temporal split, feature construction, simulated-label generation, evaluation, explainability, and review-queue economics.

## Executive result

The checked-in implementation is internally consistent with its stated prototype scope. The reviewed training path uses a chronological train/validation/test split; category vocabularies are fitted on training rows; LightGBM early stopping and Platt calibration use validation rows; final metrics and SHAP examples use the held-out test period. The feature mart keeps simulator internals out of model features, and the dbt test explicitly rejects key label-leakage columns.

**No code change was justified by this audit.** The main remaining limitation is external validation, not a defect that can be fixed with synthetic data: these results do not establish performance against real payer adjudications or operational savings.

## Checks performed

| Area | Finding | Status |
|---|---|---|
| Temporal evaluation | Train 2008–2009, validation Jan–Jun 2010, test Jul–Dec 2010; no random split in the documented training path. | Pass |
| Preprocessing | Categorical levels are learned from training rows only; unseen and missing categories are handled explicitly. | Pass |
| Model selection | LightGBM early stopping uses validation; calibration is fitted on validation; test is reserved for final evaluation. | Pass |
| Feature leakage | Feature mart excludes CARC reason, true simulated probability and simulator rule ID; dbt has a dedicated forbidden-column assertion. | Pass |
| Historical windows | Provider denial history ends 30 days before the scored service date; member history excludes the current service day; chronic history comes from the prior year. | Pass |
| Explainability | TreeSHAP is computed from the trained LightGBM model; reported importance is explicitly described as recovering simulator patterns. | Pass |
| Business ranking | Expected-loss score is probability multiplied by claim amount; results are compared against probability-only ranking on the test sample. | Pass, subject to assumptions |
| Reproducibility | Training records seed, feature-row count, feature-file fingerprint, commit, settings and headline metrics in the run log. | Pass |

## Reported test results

The current model card and generated report agree on the principal results for the July–December 2010 test period:

- LightGBM ROC-AUC: **0.7828**
- LightGBM PR-AUC: **0.4967**
- Recall in the top 10% by denial probability: **0.5206**
- Brier score: **0.0626**
- Expected calibration error: **0.0014 raw** versus **0.0016 after Platt scaling**

The 19-feature model is reported as no worse than the 21-feature ablation that included diagnosis group and DRG. The small differences should not be presented as a meaningful performance gain.

At a 10% review share, the report estimates that expected-loss ranking captures **90.22% of denied dollars**, compared with **71.73%** for probability-only ranking. The corresponding estimated net benefits are approximately **$7.20M** and **$5.64M** in the report's test-period calculation.

These are retrospective results against simulated labels, not measured payer outcomes. The financial calculation assumes a **$10 review cost per claim** and that **50% of caught denials can be fixed**. Neither assumption is an observed operational value; the results must not be described as realized savings, guaranteed ROI, or a validated business case.

## Important boundaries and residual risks

1. **Synthetic target:** denial labels, denial reasons, filing lag and authorization fields are simulated. The model primarily demonstrates recovery of patterns intentionally encoded by the simulator.
2. **Oracle is not a deployable benchmark:** the oracle uses the simulator's hidden true probability and is only an upper bound within this synthetic experiment.
3. **Temporal coverage:** the held-out test period is only the second half of 2010. It does not establish performance under current payer rules, coding practices, benefit designs or provider workflows.
4. **Operational economics:** the review-cost and fix-rate assumptions need to be replaced with measured values from a real workflow. A review queue also needs capacity, turnaround-time and intervention-outcome measurement.
5. **Subgroups:** inpatient test volume is small relative to carrier claims; subgroup metrics are noisy. Existing claim-type reporting is not a fairness or clinical-safety assessment.
6. **Deployment boundary:** this portfolio prototype is not validated or approved for patient-level production use, and it must not be used to make care, coverage or payment decisions.

## Gate to real-world validation

The following work cannot be truthfully marked complete without an authorized, appropriately governed real-world dataset and domain owners:

- Obtain adjudicated claim outcomes with payer, plan, service date, denial reason and appeal/reversal outcomes, under appropriate privacy, security and legal controls.
- Define the prediction timestamp and build features using only information available at that timestamp; prevent post-submission or post-adjudication fields from entering the feature set.
- Rebuild temporal and payer-separated holdouts, compare with operational baselines, and measure discrimination, calibration, precision/recall at actual review capacity, and dollar-weighted capture.
- Validate calibration and error rates by payer, claim type, provider cohort and relevant member groups, with confidence intervals and minimum sample-size rules.
- Run a prospective shadow evaluation before any workflow intervention; measure reviewer time, fix rate, appeal outcomes, false positives and net benefit using observed costs.
- Obtain privacy/security, compliance and clinical/revenue-cycle sign-off before considering any production use.

## Phase decision

**Code-side ML and business-claims audit: complete.** No unsupported claim was promoted and no code change was warranted from the inspected evidence.

**Real payer validation and production approval: not complete; blocked on external data, governance and prospective evidence.** Keep all portfolio/demo surfaces explicit that denial labels and ROI are simulated/assumption-based.
