from pathlib import Path

from src.project_assistant import (
    Passage,
    ProjectAssistant,
    _split_markdown,
    load_passages,
)


def test_markdown_passages_keep_source_and_heading():
    content = "# Intro\nFirst paragraph.\n\n## Model\nROC-AUC is 0.78.\n"
    passages = _split_markdown("docs/example.md", content)
    assert [(p.source, p.heading) for p in passages] == [
        ("docs/example.md", "Intro"),
        ("docs/example.md", "Model"),
    ]
    assert "ROC-AUC" in passages[1].text


def test_markdown_headings_inside_fenced_code_do_not_change_section():
    content = (
        "# Setup\n"
        "Example configuration:\n"
        "```markdown\n"
        "# This is code, not a heading\n"
        "## Neither is this\n"
        "```\n"
        "\n"
        "## Actual section\n"
        "The real section starts here.\n"
    )
    passages = _split_markdown("docs/example.md", content)
    assert passages[0].heading == "Setup"
    assert "# This is code, not a heading" in passages[0].text
    assert "## Neither is this" in passages[0].text
    assert passages[1].heading == "Actual section"


def test_assistant_retrieves_evidence_and_abstains():
    passages = [
        Passage(
            "docs/model.md",
            "Metrics",
            "LightGBM test ROC-AUC was 0.783 and PR-AUC was 0.497.",
        ),
        Passage(
            "docs/data.md",
            "Leakage",
            "Provider history uses a 30-day feedback lag.",
        ),
    ]
    assistant = ProjectAssistant(passages, min_score=0.01)
    answer = assistant.answer("What was the LightGBM ROC-AUC?")
    assert answer["status"] == "answered"
    assert answer["evidence"][0].passage.source == "docs/model.md"
    assert "0.783" in answer["evidence"][0].passage.text

    unknown = assistant.answer("What is the capital of France?")
    assert unknown["status"] == "abstain"
    assert unknown["evidence"] == []


def test_blank_question_returns_no_evidence():
    assistant = ProjectAssistant([Passage("README.md", "Overview", "Project documentation.")])
    assert assistant.search("   ") == []


def test_non_positive_result_limit_returns_no_evidence():
    assistant = ProjectAssistant([Passage("README.md", "Overview", "Project documentation.")])
    assert assistant.search("project documentation", k=0) == []
    assert assistant.search("project documentation", k=-1) == []


def test_repository_documentation_is_indexed():
    passages = load_passages(Path(__file__).resolve().parents[1])
    assert len(passages) > 10
    assert any(p.source == "README.md" for p in passages)
    assert any(p.source == "docs/model_card.md" for p in passages)
    assert any(p.source == "docs/DEPLOYMENT.md" for p in passages)
    assert any(p.source == "docs/AGILE_DELIVERY_PLAN.md" for p in passages)
