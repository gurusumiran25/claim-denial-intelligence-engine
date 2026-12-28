# ruff: noqa: E501
"""Free, offline conversational project guide for the Streamlit app."""

from __future__ import annotations

import re

import streamlit as st

from src.project_assistant import build_assistant

EXAMPLE_QUESTIONS = (
    "What does this project do?",
    "How are claims prioritized?",
    "What are the project limitations?",
)


VAGUE_FOLLOW_UPS = {
    "why",
    "how",
    "explain",
    "tell me more",
    "more",
    "can you explain",
    "could you explain",
    "please explain",
    "what about that",
    "go on",
    "elaborate",
}


def is_vague_follow_up(prompt: str) -> bool:
    """Recognize short follow-ups consistently, ignoring case and punctuation."""
    normalized = re.sub(r"[.!?]+$", "", " ".join(prompt.lower().split())).strip()
    return normalized in VAGUE_FOLLOW_UPS


FAQ = [
    (
        (
            "what can you do",
            "what can i ask",
            "what can you help with",
            "what can you help me with",
            "how can you help",
            "what questions can i ask",
            "what do you know about this project",
        ),
        "assistant_help",
        """## What you can ask the project assistant

I can help explain this repository using its documented project facts. Try asking about:
- **Business purpose:** why the project exists and the revenue-cycle problem it demonstrates.
- **Product walkthrough:** what each of the seven dashboard pages does.
- **Technical design:** the data pipeline, feature engineering, model, SHAP explanations, API and deployment.
- **Evidence and results:** documented test metrics, expected-loss ranking and ROI assumptions.
- **Controls and limitations:** simulated labels, leakage controls, appeal evidence gates, CI coverage and what is still needed before real-payer use.

I use deterministic FAQ answers and local documentation retrieval, not a general-purpose LLM. I show repository evidence when available and may abstain when the documentation does not support an answer.""",
    ),
    (
        ("why", "problem", "purpose", "built", "made", "need"),
        "purpose",
        """## Why this project exists

Healthcare revenue-cycle teams cannot manually investigate every claim before submission. A queue sorted only by denial probability can overlook high-value claims. This prototype helps reviewers focus limited time on claims with the greatest estimated financial exposure, understand risk drivers, test possible corrections, investigate denial patterns, and prepare evidence-aware appeal drafts.""",
    ),
    (
        (
            "market",
            "industry",
            "required",
            "business need",
            "revenue cycle",
            "help hospitals",
            "help providers",
            "how does this help",
            "how can this help",
            "reduce denials",
            "reduce claim denials",
            "prevent denials",
            "avoid denials",
            "reduce rework",
            "claim rework",
            "improve reimbursement",
            "faster reimbursement",
            "denial management",
            "provider teams",
        ),
        "market",
        """## Market need

Providers and revenue-cycle teams face claim rework, delayed reimbursement, avoidable denials, administrative cost, and limited reviewer capacity. A useful decision-support workflow should prioritize work by financial exposure, explain why a claim is flagged, and keep a human reviewer in control. This project demonstrates that workflow; it does not claim measured customer demand or commercial adoption.""",
    ),
    (
        (
            "who is this for",
            "who is this project for",
            "who are the users",
            "intended users",
            "target users",
            "who would use this",
            "revenue-cycle managers",
            "claim analysts",
            "appeals staff",
        ),
        "audience",
        """## Intended users

This prototype is designed to demonstrate support for three revenue-cycle roles:
- **Revenue-cycle managers:** decide where to focus limited pre-submission review capacity.
- **Claim analysts:** investigate claim-level risk drivers, root-cause patterns and possible corrections.
- **Appeals staff:** prepare an initial evidence-aware appeal draft after verifying the supporting records and payer policy.

It is a human-in-the-loop decision-support prototype, not an autonomous claims or appeals system. Its simulated denial labels mean the workflow still needs validation on real adjudicated payer data before operational use.""",
    ),
    (
        ("impact", "value", "benefit", "outcome", "roi", "money", "financial"),
        "impact",
        """## Demonstrated business impact

On this project's synthetic-label test period, ranking by expected loss captured about 90% of simulated denied dollars in the top 10% of claims, versus about 72% when ranking by denial probability alone. The ROI simulator exposes review-cost and fix-rate assumptions. These are back-test results under simulated labels—not realized savings, payer outcomes, or a guaranteed return.""",
    ),
    (
        (
            "what makes this project different",
            "what makes this different",
            "what sets this project apart",
            "what is unique about this project",
            "what makes it stand out",
            "project differentiator",
            "why should a hospital use this",
            "why should providers use this",
            "why would a provider use this",
            "how is this useful to hospitals",
            "how is this useful to providers",
            "what is the business value",
            "business value of this project",
            "how does this save time",
            "how does this save money",
        ),
        "differentiators",
        """## What distinguishes this prototype

The project connects several steps into one review workflow rather than presenting a risk score alone:
- **Financial prioritization:** expected-loss ranking considers both denial probability and claim amount.
- **Reviewable explanations:** SHAP drivers and what-if scenarios help analysts investigate flagged claims.
- **Operational context:** root-cause analysis and an ROI simulator connect model outputs to review capacity and financial assumptions.
- **Evidence controls:** the appeal copilot requires policy support and confirmed records, and abstains when evidence is insufficient.
- **Reproducible delivery:** chronological evaluation, leakage checks, an offline demo, API, Docker and automated CI support repeatable review.

These are integrated design choices in this portfolio prototype, not a claim that the features are unique in the market or validated in real payer operations. Denial labels are simulated.""",
    ),
    (
        (
            "technology",
            "technologies",
            "tech",
            "tools",
            "language",
            "framework",
            "libraries",
            "stack",
        ),
        "technology",
        """## Technology stack

- **Python:** ingestion, feature engineering, modeling, analytics and application logic.
- **Pandas / NumPy / PyArrow:** tabular processing and Parquet data.
- **DuckDB:** local analytical warehouse and reproducible full-data build.
- **dbt:** staged transformations, feature marts and data-quality/leakage tests.
- **scikit-learn:** baseline modeling, TF-IDF retrieval and evaluation utilities.
- **LightGBM:** gradient-boosted denial-risk model.
- **SHAP:** claim-level model-driver explanations.
- **FastAPI / Pydantic / Uvicorn:** validated prediction and what-if API.
- **Streamlit / Altair:** interactive dashboard and visual analytics.
- **Docker / GitHub Actions / pytest / Ruff:** packaging, automated tests, linting and CI.

The deployed dashboard runs from its bundled demo assets; it does not need a paid AI API.""",
    ),
    (
        (
            "architecture",
            "flow",
            "pipeline",
            "end to end",
            "workflow",
            "what is this project",
            "what does this project do",
            "what does the system do",
            "explain this project",
            "project overview",
        ),
        "architecture",
        """## End-to-end architecture

CMS DE-SynPUF Sample 1 files are cleaned into claim-level data. A reproducible simulator creates demonstration denial labels and submission fields. DuckDB/dbt builds time-aware, leakage-controlled features. Logistic regression and LightGBM are evaluated chronologically; SHAP and calibration checks support interpretation. A demo bundle feeds the Streamlit dashboard and FastAPI endpoints. Separate modules provide root-cause analysis, ROI scenarios, policy-note retrieval for appeal drafting, and this offline project Q&A assistant.""",
    ),
    (
        (
            "dashboard",
            "dashboard pages",
            "pages",
            "tabs",
            "overview page",
            "risk queue page",
            "root causes page",
            "model and drift page",
            "roi simulator page",
            "appeal copilot page",
            "ask the project page",
        ),
        "dashboard_pages",
        """## Streamlit dashboard pages

The application has seven pages:
1. **Overview:** portfolio and operational summary.
2. **Risk queue:** claim-level denial risk, expected-loss prioritization, SHAP explanations and corrective what-if scenarios.
3. **Root causes:** denial patterns and financial concentration.
4. **Model and drift:** model evaluation, calibration, feature drivers and drift monitoring.
5. **ROI simulator:** review-capacity, review-cost and expected-value scenarios.
6. **Appeal copilot:** policy-note retrieval, evidence checks and guarded appeal drafts.
7. **Ask the project:** offline documentation search with source passages and cite-or-abstain behavior.

The pages support human review; they do not automatically submit claims or appeals.""",
    ),
    (
        (
            "expected loss",
            "risk queue",
            "prioritize",
            "prioritized",
            "claims prioritized",
            "how are claims prioritized",
            "how claims are prioritized",
            "prioritization",
            "claim ranking",
            "rank claims",
            "risk score",
            "denial probability",
            "claim amount",
            "financial exposure",
        ),
        "risk_queue",
        """## Risk queue and expected-loss prioritization

The risk queue estimates denial probability and expected financial exposure. Expected loss is calculated as predicted denial probability multiplied by claim amount. This helps reviewers prioritize potentially expensive claims instead of sorting by probability alone. In the documented synthetic-label test period, the top 10% by expected loss captured about 90% of simulated denied dollars, compared with about 72% for probability-only ranking. These are back-test results, not guaranteed savings or real-payer outcomes.""",
    ),
    (
        ("shap", "feature driver", "risk driver", "explainability", "explain a claim"),
        "shap",
        """## SHAP explanations and claim drivers

The project uses TreeSHAP to explain the LightGBM prediction for an individual claim. The explanation identifies model features that push the score higher or lower and helps a reviewer inspect why a claim was flagged. These are contributions to the model prediction, not proof of causation, a clinical judgment, or a guarantee that changing a feature will change the payer's decision.""",
    ),
    (
        ("what-if", "what if", "scenario", "authorization correction", "test a correction"),
        "what_if",
        """## What-if analysis

The what-if workflow lets a reviewer compare the model's current claim-risk estimate with a scenario in which a selected submission field is corrected, such as authorization status. The API exposes this through the /whatif endpoint. It is a model-based scenario, not a confirmed payer response or a promise that the correction will prevent a denial. Reviewers must verify the underlying facts before acting.""",
    ),
    (
        ("appeal copilot", "appeal letter", "appeal draft", "supporting records", "appeal"),
        "appeal",
        """## Evidence-aware appeal copilot

The appeal copilot combines a rule-based playbook with offline retrieval over policy notes. It only drafts arguments when relevant policy support is retrieved and the user confirms that supporting records are available. If evidence is missing or retrieval is insufficient, it abstains rather than inventing citations or clinical facts. The output is a draft for human review—not legal or clinical advice and not an automatic payer submission.""",
    ),
    (
        ("model", "lightgbm", "accuracy", "roc", "auc", "metrics", "performance"),
        "model",
        """## Model and evaluation

The project compares a logistic-regression baseline with LightGBM using chronological train, validation and test periods. The documented LightGBM test ROC-AUC is 0.783 and PR-AUC is 0.497 on simulated labels. Expected-loss ranking is probability multiplied by claim amount. SHAP explains drivers; calibration and drift views help assess model behavior. Because the labels are simulated, these metrics do not estimate real-payer performance.""",
    ),
    (
        (
            "phi",
            "protected health information",
            "patient information",
            "patient data",
            "real patient data",
            "real patient records",
            "upload medical records",
            "hipaa",
            "hipaa compliant",
            "is my data safe",
            "can i upload patient data",
            "can i upload real patient data",
            "can i upload real records",
        ),
        "privacy_safety",
        """## Patient data and privacy boundary

Do not enter, upload or process real patient information (PHI) in this portfolio demo. The project is built around public synthetic CMS DE-SynPUF data and simulated denial labels; it has not been assessed or certified for HIPAA compliance and is not approved for handling production patient records. Before any real-world use, an organization would need an appropriately secured environment, access controls, encryption, audit logging, retention rules, contractual approvals and a formal privacy/security assessment. Use only synthetic or properly de-identified data in this demonstration.""",
    ),
    (
        ("data", "cms", "synpuf", "synthetic", "label"),
        "data",
        """## Data and important caveat

The project uses public CMS DE-SynPUF Sample 1 claims. The data is synthetic, and denial outcomes plus filing-lag and authorization fields are simulated because the public source does not provide the target outcome needed for this exercise. The full-data pipeline processed about 5.07 million cleaned claims. This is suitable for demonstrating engineering and methodology, not validating performance on real adjudicated claims.""",
    ),
    (
        ("agile", "jira", "scrum", "sprint", "user story", "brd"),
        "delivery",
        """## Business analysis and Agile delivery

The repository includes a BRD/portfolio-oriented requirements story, a Jira-style epic and user-story plan, acceptance criteria, traceability and UAT scenarios. The delivery plan is documented as a reconstructed/proposed Scrum framework for a solo portfolio project. Do not present proposed ceremonies or Jira tickets as proof that a live team Jira board or formal Scrum ceremonies took place.""",
    ),
    (
        (
            "limitation",
            "limitations",
            "project limitations",
            "what are the project limitations",
            "what are its limitations",
            "production",
            "real world",
            "real payer",
            "privacy",
            "security",
            "future",
        ),
        "limitations",
        """## Limitations and next steps

This is a portfolio decision-support prototype—not a production healthcare service. Labels are simulated; CMS DE-SynPUF is synthetic; policy notes are summaries; ROI assumptions are illustrative; and the appeal tool is a drafting aid, not legal/clinical advice or an automatic submission system. Before real use, validate on adjudicated payer data, replace generic notes with payer-specific contracts, complete privacy/security controls for PHI, add audit and durable feedback workflows, independently evaluate the model, and integrate with reviewer operations.""",
    ),
    (
        ("deployment", "deployed", "hosting", "railway", "run locally", "start locally"),
        "deployment",
        """## Hosting and running the project

The project owner has confirmed that the portfolio website is currently working on Railway. Preserve the existing working Railway service; do not create a replacement or change its configuration just to match documentation. The repository deployment guide deliberately does not assume a public URL, service name, plan, region or start command.

The Streamlit UI is the portfolio-facing application. FastAPI is a separate optional API entry point. For local use, install requirements-dev.txt and requirements-app.txt, then run streamlit run app/streamlit_app.py. The API can be started separately with Uvicorn. See docs/DEPLOYMENT.md for the safe-deployment checklist.""",
    ),
    (
        ("resume", "interview", "project summary", "elevator pitch", "pitch"),
        "pitch",
        """## Interview-ready summary

“I built an end-to-end healthcare claims analytics prototype that prioritizes claims for pre-submission review. It combines a leakage-aware data pipeline, dbt feature engineering, chronological model evaluation, LightGBM risk scoring, SHAP explanations, expected-loss ranking, root-cause analysis, what-if scenarios, ROI analysis, an evidence-gated appeal copilot, FastAPI and Streamlit. The key demonstration is that expected-loss ranking captures more simulated denied dollars within a constrained review queue than probability-only ranking. The main limitation is that denial labels are simulated, so real-payer validation remains future work.”""",
    ),
    (
        (
            "leakage",
            "data leakage",
            "temporal split",
            "time-based split",
            "lookback",
            "feedback lag",
        ),
        "leakage",
        """## Preventing target leakage

The project uses chronological train, validation and test periods so future claims do not inform earlier predictions. Provider-history features use a 90-day lookback that ends 30 days before the claim, and member history excludes the current day. Simulator internals and denial reason codes are excluded from model features. dbt tests check the feature windows and leakage-sensitive fields. These controls reduce known leakage paths; they do not replace independent review of every feature and data dependency.""",
    ),
    (
        (
            "why no llm",
            "no llm",
            "offline assistant",
            "tf-idf",
            "retrieval",
            "paid llm api",
            "paid api",
            "api key",
        ),
        "assistant_design",
        """## Why the assistant is offline and retrieval-based

The project assistant uses local TF-IDF retrieval over committed Markdown documentation and returns source passages. The dashboard FAQ uses deterministic templates for common project questions. This avoids paid API usage, external network dependencies and unsupported free-form claims. When retrieval cannot find enough evidence, the documentation assistant abstains. The trade-off is that it is not a general-purpose conversational LLM and its answers are limited by the quality and coverage of project documentation.""",
    ),
    (
        (
            "api",
            "endpoint",
            "endpoints",
            "api endpoint",
            "fastapi",
            "predict endpoint",
            "rank endpoint",
            "whatif endpoint",
            "http 422",
        ),
        "api",
        """## API design

FastAPI exposes validated claim-scoring and decision-support endpoints. GET /health reports service/model readiness; GET /model describes the model and feature contract; POST /predict scores one claim and can include explanations; POST /whatif compares hypothetical corrections; and POST /rank sorts batches by expected loss. Pydantic validation rejects invalid field types and ranges. If the model is unavailable, the service reports that state and scoring endpoints return a service-unavailable response. See docs/API.md for request examples and the exact contract.""",
    ),
    (
        (
            "ci",
            "continuous integration",
            "github actions",
            "automated tests",
            "docker smoke",
            "ruff",
        ),
        "ci",
        """## Engineering quality and CI

GitHub Actions runs the automated test and lint/format checks, builds the Docker image and performs API smoke checks, captures Streamlit screenshots/demo artifacts, and validates the DuckDB/dbt fixture integration. Pytest covers application and data behavior. These checks improve reproducibility and catch regressions; a green CI run is not equivalent to production security, clinical validation or real-payer acceptance testing.""",
    ),
    (
        (
            "unknown coverage",
            "null coverage",
            "inactive coverage",
            "coverage semantics",
            "missing beneficiary",
        ),
        "coverage",
        """## Handling unknown versus inactive coverage

The data pipeline distinguishes unknown coverage from known inactive coverage. If beneficiary-year source data is unavailable, coverage remains NULL rather than being treated as inactive. Only known inactive coverage can trigger the inactive-coverage simulator rule. This avoids converting missing source data into a false negative fact and is covered by regression tests and nullable dbt reporting.""",
    ),
]


def answer_question(question: str, assistant=None, context: str | None = None) -> dict:
    """Return a useful FAQ answer plus source-backed repository passages."""
    query = " ".join(question.lower().split())
    if not query:
        return {
            "answer": (
                "Ask about the project, business purpose, market need, data, model, "
                "technology, impact or limitations."
            ),
            "evidence": [],
        }

    def select_faq(candidate: str):
        def phrase_matches(term: str) -> bool:
            # Match whole words/phrases, not arbitrary substrings (e.g. "tech" in "technicality").
            return re.search(rf"(?<!\w){re.escape(term)}(?!\w)", candidate) is not None

        scored = []
        for item in FAQ:
            matches = [term for term in item[0] if phrase_matches(term)]
            if matches:
                # Prefer the most specific matched phrase; use total matched phrase length
                # as a deterministic tie-breaker for questions containing several intents.
                scored.append((max(map(len, matches)), sum(map(len, matches)), item))
        return max(
            scored,
            key=lambda result: (result[0], result[1]),
            default=(0, 0, None),
        )[2]

    # Short conversational prompts such as "Why?" are follow-ups, not
    # standalone purpose questions. Let the previous question supply their topic.
    vague_follow_up = is_vague_follow_up(question)
    selected = None if context and vague_follow_up else select_faq(query)
    retrieval_query = question
    if context and context.strip() and vague_follow_up:
        retrieval_query = f"{context.strip()} {question}"
        if selected is None:
            selected = select_faq(" ".join(retrieval_query.lower().split()))

    if assistant is None:
        assistant = build_assistant()

    evidence = assistant.answer(retrieval_query, k=3).get("evidence", [])
    if selected:
        answer = selected[2]
    elif evidence:
        answer = (
            "I found relevant information in the project's own documentation. "
            "Here are the most useful source passages."
        )
    else:
        answer = (
            "I couldn't find enough support for that question in the project knowledge I have. "
            "Try asking about the business problem, market need, architecture, technology stack, "
            "data, model results, expected-loss ranking, ROI, Agile delivery or limitations."
        )
    return {"answer": answer, "evidence": evidence}


def latest_user_question(messages: list[dict]) -> str | None:
    """Return the most recent user prompt, ignoring assistant messages."""
    return next(
        (item["content"] for item in reversed(messages) if item.get("role") == "user"),
        None,
    )


def trim_chat_history(messages: list[dict], limit: int = 12) -> list[dict]:
    """Keep only the newest chat messages so session state stays bounded."""
    if limit <= 0:
        return []
    return messages[-limit:]


def latest_context_question(messages: list[dict]) -> str | None:
    """Return the latest substantive user prompt, skipping vague follow-ups."""
    for item in reversed(messages):
        if item.get("role") != "user":
            continue
        prompt = item.get("content", "").strip()
        if prompt and not is_vague_follow_up(prompt):
            return prompt
    return None


@st.cache_resource(show_spinner="Preparing the offline project knowledge…")
def _assistant():
    return build_assistant()


def render_chatbot() -> None:
    """Render a compact chat popover on every dashboard page."""
    _, right = st.columns([5, 1])
    with right:
        with st.popover("💬 Ask CDE", use_container_width=True):
            st.caption("Free offline project assistant · no API key or internet required")
            st.write(
                "Ask about the project, business case, technologies, model, impact or limitations."
            )
            messages = st.session_state.setdefault("cde_chat_messages", [])
            with st.form("cde_chat_form", clear_on_submit=True):
                question = st.text_input(
                    "Your question",
                    placeholder="Why is this project needed in the market?",
                    label_visibility="collapsed",
                )
                submitted = st.form_submit_button("Send", type="primary", use_container_width=True)
            st.caption("Not sure where to start? Try one:")
            example_columns = st.columns(len(EXAMPLE_QUESTIONS))
            for column, example in zip(example_columns, EXAMPLE_QUESTIONS, strict=True):
                with column:
                    if st.button(example, key=f"cde_example_{example}", use_container_width=True):
                        question = example
                        submitted = True
            if submitted and question.strip():
                previous_question = latest_context_question(messages)
                result = answer_question(
                    question,
                    _assistant(),
                    context=previous_question,
                )
                sources = [
                    (item.passage.source, item.passage.heading, item.passage.text[:900])
                    for item in result["evidence"]
                ]
                messages.append({"role": "user", "content": question.strip()})
                messages.append(
                    {"role": "assistant", "content": result["answer"], "sources": sources}
                )
                messages[:] = trim_chat_history(messages)
            for item in messages:
                with st.chat_message(item["role"]):
                    st.markdown(item["content"])
                    if item.get("sources"):
                        with st.expander("Repository evidence"):
                            for source, heading, excerpt in item["sources"]:
                                st.markdown(f"**{heading}** · {source}")
                                st.caption(excerpt)
