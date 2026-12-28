# UAT Test Cases — Claim Denial Intelligence Engine

## Purpose and execution rules
This is a proposed reviewer-led acceptance checklist, not a record of completed UAT. Every case is Not run until a tester records the date, tested commit, observed result and evidence link. Use only synthetic demo data; never enter real patient or payer data.

## Test cases

| ID | Priority / area | Preconditions | Steps | Expected result | Status |
|---|---|---|---|---|---|
| CDE-UAT-001 | Must — App launch | Dependencies and demo bundle available | Start Streamlit and open the local URL. | App loads and discloses prototype and data limitations. | Not run |
| CDE-UAT-002 | Must — Risk queue | App running with demo data | Open Risk Queue and compare risk, claim amount and expected-loss ordering. | Required values display; ranking follows documented expected-loss logic. | Not run |
| CDE-UAT-003 | Must — Explainability | A demo claim is available | Select a claim and inspect risk band, probability and model drivers. | Claim context and model drivers are visible and identified as model outputs. | Not run |
| CDE-UAT-004 | Must — What-if | Claim detail open | Apply a supported what-if correction and compare scores. | Scenario result updates without mutating the source claim; no causal guarantee is implied. | Not run |
| CDE-UAT-005 | Should — Root causes | Demo data loaded | Inspect denial categories and financial concentration. | Aggregations render and simulated-label caveat is visible. | Not run |
| CDE-UAT-006 | Should — ROI simulator | ROI page available | Change review-capacity assumptions and inspect outputs. | Outputs respond and assumptions remain visible; no realized savings are claimed. | Not run |
| CDE-UAT-007 | Must — Appeal abstention | Appeal copilot available; no evidence declared | Request a draft without required evidence. | Copilot abstains or clearly reports insufficient evidence; it invents no facts. | Not run |
| CDE-UAT-008 | Must — Appeal evidence | Supported demo evidence inputs available | Declare available evidence and request a draft. | Draft uses supported evidence and available references; policy content is labeled demo-only. | Not run |
| CDE-UAT-009 | Must — API readiness | API running | Request /health and /ready. | Documented health responses return; readiness is not represented as production approval. | Not run |
| CDE-UAT-010 | Should — API prediction | API running; sample payload available | Submit documented sample to /predict. | Response follows documented schema and returns a model result. | Not run |
| CDE-UAT-011 | Must — Limitations | README, model card, BRD and RTM available | Review data, model and product caveats. | Synthetic labels, human oversight and non-production boundaries are consistently disclosed. | Not run |

## Test execution record
For each case, record tester, date, tested commit SHA, environment, actual result, evidence link, defect ID and retest outcome.

| Role | Name | Decision | Date | Evidence |
|---|---|---|---|---|
| Business reviewer | To be assigned | Pending | — | — |
| Technical reviewer | To be assigned | Pending | — | — |

## Exit criteria
- All Must cases executed with evidence.
- No open critical/high-severity defects affecting core prototype workflows.
- Failed or blocked cases have an issue, owner and disposition.
- Reviewer understands synthetic labels and non-production limitations.

**Sign-off is pending.** No payer, compliance or business approval is claimed.
