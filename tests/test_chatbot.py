from src.app_support.chatbot import (
    EXAMPLE_QUESTIONS,
    answer_question,
    latest_context_question,
    latest_user_question,
    trim_chat_history,
)


class EmptyAssistant:
    def answer(self, question, k=3):
        return {"status": "abstain", "evidence": []}


def test_example_prompts_are_covered_by_chatbot_faqs():
    expected_sections = (
        "End-to-end architecture",
        "Risk queue and expected-loss prioritization",
        "Limitations and next steps",
    )
    assert len(EXAMPLE_QUESTIONS) == len(expected_sections)
    for question, expected in zip(EXAMPLE_QUESTIONS, expected_sections, strict=True):
        result = answer_question(question, EmptyAssistant())
        assert expected in result["answer"]


def test_chatbot_answers_common_project_questions_without_external_ai():
    assistant = EmptyAssistant()
    questions = [
        ("Why was this project made?", "Why this project exists"),
        ("Why is this required in the market?", "Market need"),
        ("What technologies were used?", "Technology stack"),
        ("What impact does it make?", "Demonstrated business impact"),
    ]
    for question, expected in questions:
        result = answer_question(question, assistant)
        assert expected in result["answer"]


def test_chatbot_explains_intended_users_and_their_workflows():
    for question in (
        "Who is this project for?",
        "Who are the intended users?",
        "Would claim analysts and appeals staff use this?",
    ):
        result = answer_question(question, EmptyAssistant())
        assert "Intended users" in result["answer"]
        assert "Revenue-cycle managers" in result["answer"]
        assert "Claim analysts" in result["answer"]
        assert "Appeals staff" in result["answer"]
        assert "human-in-the-loop" in result["answer"]


def test_chatbot_routes_business_value_and_adoption_questions_to_differentiators():
    for question in (
        "Why should a hospital use this?",
        "How is this useful to providers?",
        "What is the business value of this project?",
        "How does this save time?",
    ):
        result = answer_question(question, EmptyAssistant())
        assert "What distinguishes this prototype" in result["answer"]
        assert "not a claim" in result["answer"]


def test_chatbot_routes_plain_language_provider_benefit_questions_to_market_need():
    for question in (
        "How does this help providers?",
        "How can this help?",
        "Can it prevent denials and speed up reimbursement?",
        "What does denial management improve for hospitals?",
    ):
        result = answer_question(question, EmptyAssistant())
        assert "Market need" in result["answer"]
        assert "does not claim measured customer demand" in result["answer"]


def test_chatbot_routes_provider_business_value_questions_to_market_need():
    for question in (
        "How can this help hospitals reduce denials?",
        "Can this reduce claim rework for provider teams?",
        "How can providers improve reimbursement?",
    ):
        result = answer_question(question, EmptyAssistant())
        assert "Market need" in result["answer"]
        assert "does not claim measured customer demand" in result["answer"]


def test_chatbot_explains_project_differentiators_without_claiming_market_uniqueness():
    for question in (
        "What makes this project different?",
        "What sets this project apart?",
        "What makes it stand out?",
    ):
        result = answer_question(question, EmptyAssistant())
        assert "Financial prioritization" in result["answer"]
        assert "Evidence controls" in result["answer"]
        assert "not a claim" in result["answer"]
        assert "simulated" in result["answer"]


def test_chatbot_answers_broad_project_overview_questions():
    for question in (
        "What does this project do?",
        "What does the system do?",
        "Can you explain this project?",
        "Give me a project overview.",
    ):
        result = answer_question(question, EmptyAssistant())
        assert "End-to-end architecture" in result["answer"]
        assert "Streamlit dashboard" in result["answer"]


def test_chatbot_explains_its_own_capabilities_and_boundaries():
    result = answer_question("What can you help me with?", EmptyAssistant())
    answer = result["answer"]
    assert "seven dashboard pages" in answer
    assert "local documentation retrieval" in answer
    assert "not a general-purpose LLM" in answer
    assert "may abstain" in answer


def test_chatbot_explains_all_seven_dashboard_pages():
    result = answer_question("What pages are in the dashboard?", EmptyAssistant())
    answer = result["answer"]
    for page in (
        "Overview",
        "Risk queue",
        "Root causes",
        "Model and drift",
        "ROI simulator",
        "Appeal copilot",
        "Ask the project",
    ):
        assert page in answer
    assert "do not automatically submit claims or appeals" in answer


def test_chatbot_warns_against_entering_real_patient_information():
    for question in (
        "Can I upload real patient data?",
        "Is this HIPAA compliant?",
        "Can I use PHI in this demo?",
    ):
        result = answer_question(question, EmptyAssistant())
        assert "Do not enter, upload or process real patient information" in result["answer"]
        assert "has not been assessed or certified for HIPAA compliance" in result["answer"]
        assert "synthetic" in result["answer"]


def test_generic_upload_question_does_not_trigger_patient_privacy_warning():
    result = answer_question("Can I upload a CSV?", EmptyAssistant())
    assert "Patient data and privacy boundary" not in result["answer"]


def test_chatbot_is_honest_about_synthetic_labels_and_production_limits():
    result = answer_question(
        "Can this be used with real payer data in production?",
        EmptyAssistant(),
    )
    assert "simulated" in result["answer"]
    assert "adjudicated payer data" in result["answer"]


def test_chatbot_falls_back_when_question_is_outside_project_knowledge():
    result = answer_question("Tell me a joke", EmptyAssistant())
    assert "couldn't find enough support" in result["answer"]


def test_chatbot_answers_deployment_and_local_run_questions():
    question = "Where is the website deployed and how do I run it locally?"
    result = answer_question(question, EmptyAssistant())
    assert "Railway" in result["answer"]
    assert "streamlit run app/streamlit_app.py" in result["answer"]
    assert "does not assume a public URL" in result["answer"]


def test_chatbot_does_not_route_generic_word_used_to_technology_faq():
    question = "What is used to decide whether a claim should be reviewed?"
    result = answer_question(question, EmptyAssistant())
    assert "Technology stack" not in result["answer"]
    assert "couldn't find enough support" in result["answer"]


def test_chatbot_explains_expected_loss_claim_prioritization():
    result = answer_question("How does the risk queue prioritize claims?", EmptyAssistant())
    assert "predicted denial probability multiplied by claim amount" in result["answer"]
    assert "about 90%" in result["answer"]
    assert "synthetic-label" in result["answer"]


def test_chatbot_routes_natural_risk_score_question_to_expected_loss_explanation():
    result = answer_question("What does a claim risk score mean?", EmptyAssistant())
    assert "Risk queue and expected-loss prioritization" in result["answer"]
    assert "predicted denial probability multiplied by claim amount" in result["answer"]


def test_chatbot_routes_financial_exposure_question_to_expected_loss_explanation():
    result = answer_question("How is financial exposure estimated for a claim?", EmptyAssistant())
    assert "Risk queue and expected-loss prioritization" in result["answer"]
    assert "predicted denial probability multiplied by claim amount" in result["answer"]


def test_chatbot_explains_shap_without_claiming_causality():
    result = answer_question("How do SHAP explanations show claim risk drivers?", EmptyAssistant())
    assert "TreeSHAP" in result["answer"]
    assert "not proof of causation" in result["answer"]


def test_chatbot_explains_what_if_scenarios_as_estimates():
    result = answer_question("What happens in a what-if authorization scenario?", EmptyAssistant())
    assert "/whatif" in result["answer"]
    assert "not a confirmed payer response" in result["answer"]


def test_chatbot_explains_appeal_copilot_evidence_gate():
    result = answer_question(
        "How does the appeal copilot use supporting records?", EmptyAssistant()
    )
    assert "policy support" in result["answer"]
    assert "abstains" in result["answer"]
    assert "not an automatic payer submission" in result["answer"]


def test_chatbot_explains_temporal_leakage_controls():
    result = answer_question("How did the project prevent data leakage?", EmptyAssistant())
    assert "chronological train, validation and test periods" in result["answer"]
    assert "30 days before the claim" in result["answer"]
    assert "denial reason codes" in result["answer"]


def test_chatbot_explains_why_project_assistant_uses_offline_retrieval():
    result = answer_question("Why did you avoid a paid LLM API?", EmptyAssistant())
    assert "local TF-IDF retrieval" in result["answer"]
    assert "abstains" in result["answer"]


def test_chatbot_routes_how_does_appeal_work_to_appeal_faq():
    result = answer_question("How does the appeal process work?", EmptyAssistant())
    assert "Evidence-aware appeal copilot" in result["answer"]


def test_chatbot_routes_how_does_api_work_to_api_faq():
    result = answer_question("How does the API work?", EmptyAssistant())
    assert "API design" in result["answer"]
    assert "POST /predict" in result["answer"]


def test_chatbot_explains_fastapi_endpoint_contract():
    result = answer_question(
        "What does the FastAPI predict and rank endpoint do?", EmptyAssistant()
    )
    assert "POST /predict" in result["answer"]
    assert "POST /rank" in result["answer"]
    assert "Pydantic validation" in result["answer"]


def test_chatbot_explains_ci_coverage():
    result = answer_question("What does GitHub Actions CI test?", EmptyAssistant())
    assert "Docker image" in result["answer"]
    assert "DuckDB/dbt" in result["answer"]


def test_chatbot_distinguishes_unknown_from_inactive_coverage():
    result = answer_question(
        "How is unknown coverage different from inactive coverage?", EmptyAssistant()
    )
    assert "NULL" in result["answer"]
    assert "known inactive coverage" in result["answer"]


def test_chatbot_uses_previous_question_for_vague_follow_up():
    result = answer_question(
        "Why?",
        EmptyAssistant(),
        context="How does the risk queue prioritize claims?",
    )
    assert "Risk queue and expected-loss prioritization" in result["answer"]
    assert "predicted denial probability multiplied by claim amount" in result["answer"]


def test_chatbot_explicit_follow_up_topic_overrides_previous_context():
    result = answer_question(
        "What are the production limitations?",
        EmptyAssistant(),
        context="How does the risk queue prioritize claims?",
    )
    assert "Limitations and next steps" in result["answer"]
    assert "not a production healthcare service" in result["answer"]


def test_chatbot_includes_previous_question_in_retrieval_context():
    class RecordingAssistant:
        question = None

        def answer(self, question, k=3):
            self.question = question
            return {"evidence": []}

    assistant = RecordingAssistant()
    answer_question(
        "Why?",
        assistant,
        context="How does the risk queue prioritize claims?",
    )
    assert assistant.question == "How does the risk queue prioritize claims? Why?"


def test_chatbot_does_not_mix_previous_topic_into_new_faq_retrieval():
    class RecordingAssistant:
        question = None

        def answer(self, question, k=3):
            self.question = question
            return {"evidence": []}

    assistant = RecordingAssistant()
    result = answer_question(
        "What are the production limitations?",
        assistant,
        context="How does the risk queue prioritize claims?",
    )
    assert "Limitations and next steps" in result["answer"]
    assert assistant.question == "What are the production limitations?"


def test_latest_user_question_ignores_assistant_replies():
    messages = [
        {"role": "user", "content": "How does the risk queue work?"},
        {"role": "assistant", "content": "It ranks by expected loss."},
        {"role": "user", "content": "Why?"},
        {"role": "assistant", "content": "Because reviewer capacity is limited."},
    ]
    assert latest_user_question(messages) == "Why?"


def test_latest_user_question_returns_none_without_user_messages():
    messages = [{"role": "assistant", "content": "Welcome to Ask CDE."}]
    assert latest_user_question(messages) is None


def test_latest_context_question_skips_vague_follow_ups():
    messages = [
        {"role": "user", "content": "How does the risk queue prioritize claims?"},
        {"role": "assistant", "content": "It ranks by expected loss."},
        {"role": "user", "content": "Why?"},
        {"role": "assistant", "content": "Because reviewer capacity is limited."},
        {"role": "user", "content": "Tell me more"},
    ]
    assert latest_context_question(messages) == "How does the risk queue prioritize claims?"


def test_chatbot_treats_polite_explain_prompt_as_contextual_follow_up():
    result = answer_question(
        "Could you explain?",
        EmptyAssistant(),
        context="How does the appeal process work?",
    )
    assert "Evidence-aware appeal copilot" in result["answer"]


def test_latest_context_question_skips_punctuated_polite_follow_ups():
    messages = [
        {"role": "user", "content": "How does the API work?"},
        {"role": "user", "content": "Could you explain?"},
        {"role": "user", "content": "Please explain!"},
    ]
    assert latest_context_question(messages) == "How does the API work?"


def test_latest_context_question_returns_none_without_substantive_prompt():
    messages = [
        {"role": "user", "content": "Why?"},
        {"role": "assistant", "content": "Please ask a topic-specific question."},
    ]
    assert latest_context_question(messages) is None


def test_trim_chat_history_keeps_only_newest_messages():
    messages = [{"content": str(index)} for index in range(15)]
    assert trim_chat_history(messages) == messages[-12:]


def test_trim_chat_history_supports_custom_limit_and_empty_history():
    messages = [{"content": str(index)} for index in range(3)]
    assert trim_chat_history(messages, limit=2) == messages[-2:]
    assert trim_chat_history(messages, limit=0) == []
    assert trim_chat_history(messages, limit=-1) == []
