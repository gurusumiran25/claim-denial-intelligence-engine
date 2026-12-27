from src.app_support.chatbot import answer_question


class EmptyAssistant:
    def answer(self, question, k=3):
        return {"status": "abstain", "evidence": []}


def test_chatbot_answers_common_project_questions_without_external_ai():
    assistant = EmptyAssistant()
    assert "Why this project exists" in answer_question("Why was this project made?", assistant)["answer"]
    assert "Market need" in answer_question("Why is this required in the market?", assistant)["answer"]
    assert "Technology stack" in answer_question("What technologies were used?", assistant)["answer"]
    assert "Demonstrated business impact" in answer_question("What impact does it make?", assistant)["answer"]


def test_chatbot_is_honest_about_synthetic_labels_and_production_limits():
    result = answer_question("Can this be used with real payer data in production?", EmptyAssistant())
    assert "simulated" in result["answer"]
    assert "adjudicated payer data" in result["answer"]


def test_chatbot_falls_back_when_question_is_outside_project_knowledge():
    result = answer_question("Tell me a joke", EmptyAssistant())
    assert "couldn't find enough support" in result["answer"]
