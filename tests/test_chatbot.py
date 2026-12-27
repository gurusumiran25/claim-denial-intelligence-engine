from src.app_support.chatbot import answer_question


class EmptyAssistant:
    def answer(self, question, k=3):
        return {"status": "abstain", "evidence": []}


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
