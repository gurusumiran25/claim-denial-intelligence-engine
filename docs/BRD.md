# Business Requirements Document (BRD) — Claim Denial Intelligence Engine

## 1. Document purpose
Define the business problem, users, scope, requirements and success measures for a portfolio prototype that helps revenue-cycle teams prioritize claim review and inspect denial-risk signals. This BRD describes a demonstrator, not a payer-approved or production clinical/financial system.

## 2. Business problem
Manual claim review can be time-consuming, and a simple probability ranking may not reflect the financial exposure associated with each claim. Reviewers also need understandable model drivers and safeguards against unsupported appeal statements.

## 3. Business objectives
- Prioritize synthetic claims using estimated denial risk and expected financial exposure.
- Explain key factors contributing to a model score.
- Allow users to explore hypothetical corrections without changing source claims.
- Summarize simulated denial patterns and review-capacity scenarios.
- Support evidence-aware appeal drafting that abstains when required evidence is not declared.
- Provide repeatable API, dashboard and automated validation evidence.

## 4. Stakeholders and users
| Stakeholder | Need |
|---|---|
| Revenue-cycle analyst | Prioritized queue, claim context and review signals |
| Claims operations manager | Portfolio-level trends and review prioritization |
| Appeal specialist | Evidence-aware draft assistance and clear abstention |
| Data/ML engineer | Reproducible pipeline, leakage controls and model evaluation |
| Compliance/domain reviewer | Transparent assumptions, provenance and human oversight |

## 5. Scope
**In scope:** public CMS DE-SynPUF synthetic claims; simulated denial labels; data preparation; dbt features; chronological model evaluation; explainability; expected-loss ranking; what-if analysis; dashboard; API; offline documentation/policy retrieval; CI evidence.

**Out of scope:** real patient data, real payer adjudication, payer-approved policy interpretation, clinical recommendations, autonomous claim edits, automated appeal submission, guaranteed savings, production access control and validated real-world denial prediction.

## 6. High-level requirements
| ID | Requirement | Priority |
|---|---|---|
| CDE-BR-01 | Ingest and clean the declared public synthetic claims source with documented missing-value semantics. | Must |
| CDE-BR-02 | Generate simulated labels with versioned rules and disclose their synthetic nature. | Must |
| CDE-BR-03 | Build time-aware features and prevent target leakage. | Must |
| CDE-BR-04 | Evaluate models using a chronological holdout and publish appropriate metrics. | Must |
| CDE-BR-05 | Rank claims using estimated expected loss and expose the calculation assumptions. | Must |
| CDE-BR-06 | Display model drivers and supported what-if comparisons. | Must |
| CDE-BR-07 | Provide root-cause and ROI-style exploratory views with assumptions visible. | Should |
| CDE-BR-08 | Require declared evidence and abstain from unsupported appeal drafting. | Must |
| CDE-BR-09 | Provide documented API/dashboard interfaces and automated checks. | Must |
| CDE-BR-10 | Preserve human review and disclose limitations throughout the product. | Must |

## 7. Non-functional requirements
- **Reproducibility:** document data versions, split strategy, feature definitions and run steps.
- **Reliability:** automated tests and data-quality checks cover critical transformations.
- **Explainability:** display model drivers and distinguish estimates from facts.
- **Safety:** no automatic claim changes or appeal submissions; abstain when evidence is insufficient.
- **Privacy:** use only the declared public synthetic dataset; do not introduce patient-identifiable information.
- **Maintainability:** modular pipeline, versioned documentation and CI checks.

## 8. Assumptions and dependencies
The source data and simulator rules are available in the repository. Denial labels are simulated, not observed payer outcomes. Model quality depends on the synthetic data and simulator. Real-world use would require payer-specific data, policy governance, security, independent validation and human workflow evaluation.

## 9. Success measures
Prototype measures include successful pipeline/test execution, chronological evaluation reporting, correct expected-loss calculation, visible explanations, safe what-if behavior and evidence-gated appeal abstention. These do not establish real denial reduction, clinical validity or realized savings.

## 10. Acceptance and sign-off
A portfolio reviewer can trace each requirement to repository artifacts and inspect the stated limitations. Business/domain acceptance for real payer use is explicitly not claimed. See the companion RTM for requirement-to-evidence mapping.
