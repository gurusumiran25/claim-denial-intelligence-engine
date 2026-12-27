"""Evidence-first, offline Q&A over the project's committed documentation.

This is deliberately extractive: it retrieves relevant passages and shows their source rather
than generating unsupported claims. No network, API key, hosted model, or external service is used.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCES = (
    "README.md",
    "docs/ARCHITECTURE.md",
    "docs/DEPLOYMENT.md",
    "docs/AGILE_DELIVERY_PLAN.md",
    "docs/PORTFOLIO_PACK.md",
    "docs/API.md",
    "docs/PROJECT_LOG.md",
    "docs/RUNBOOK.md",
    "docs/model_card.md",
    "docs/data_dictionary.md",
    "docs/data_sources.md",
    "docs/decisions.md",
    "docs/eda_findings.md",
    "docs/rag_sources.md",
    "reports/model_report.md",
    "reports/rag_eval.md",
)
ABSTAIN_SCORE = 0.055


@dataclass(frozen=True)
class Passage:
    source: str
    heading: str
    text: str


@dataclass(frozen=True)
class Evidence:
    passage: Passage
    score: float


def _split_markdown(source: str, content: str) -> list[Passage]:
    """Split markdown into heading-scoped, paragraph-sized passages."""
    heading = "Overview"
    paragraphs: list[str] = []
    passages: list[Passage] = []

    def flush() -> None:
        if not paragraphs:
            return
        body = "\n\n".join(paragraphs).strip()
        if body:
            passages.append(Passage(source, heading, body))
        paragraphs.clear()

    fence: str | None = None
    for raw in content.splitlines():
        line = raw.strip()
        if fence is not None:
            paragraphs.append(raw.rstrip())
            if re.match(rf"^{re.escape(fence[0])}{{{len(fence)}}}\\s*$", line):
                fence = None
            continue
        if re.match(r"^(`{3,}|~{3,})", line):
            paragraphs.append(raw.rstrip())
            fence = line[: len(line) - len(line.lstrip("`~"))]
        elif re.match(r"^#{1,6}(?:\\s+|$)", line):
            flush()
            heading = line.lstrip("#").strip() or "Overview"
        elif not line:
            flush()
        elif line.startswith("|") and paragraphs and paragraphs[-1].startswith("|"):
            paragraphs[-1] += "\n" + line
        elif line.startswith("|"):
            flush()
            paragraphs.append(line)
        else:
            paragraphs.append(line)
        if sum(len(part) for part in paragraphs) > 1800 and fence is None:
            flush()
    flush()
    return passages


def load_passages(
    root: Path | None = None, sources: tuple[str, ...] = DEFAULT_SOURCES
) -> list[Passage]:
    """Load available project markdown files; missing optional documents are skipped."""
    base = root or ROOT
    passages: list[Passage] = []
    for relative in sources:
        path = base / relative
        if path.is_file():
            passages.extend(_split_markdown(relative, path.read_text(encoding="utf-8")))
    return passages


class ProjectAssistant:
    """Local TF-IDF search with explicit evidence and a cite-or-abstain threshold."""

    def __init__(self, passages: list[Passage], min_score: float = ABSTAIN_SCORE) -> None:
        if not passages:
            raise ValueError("Project assistant needs at least one documentation passage.")
        self.passages = passages
        self.min_score = min_score
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2), sublinear_tf=True, stop_words="english"
        )
        self.matrix = self.vectorizer.fit_transform([p.text for p in passages])

    def search(self, question: str, k: int = 4) -> list[Evidence]:
        query = re.sub(r"\s+", " ", question).strip()
        if not query or k <= 0:
            return []
        scores = linear_kernel(self.vectorizer.transform([query]), self.matrix).ravel()
        order = scores.argsort()[::-1]
        found: list[Evidence] = []
        seen: set[tuple[str, str]] = set()
        for index in order:
            passage = self.passages[int(index)]
            identity = (passage.source, passage.heading)
            if identity in seen:
                continue
            seen.add(identity)
            score = float(scores[index])
            if score < self.min_score:
                break
            found.append(Evidence(passage, score))
            if len(found) >= max(1, k):
                break
        return found

    def answer(self, question: str, k: int = 4) -> dict:
        """Return only retrieved evidence; never invent a synthesized answer."""
        evidence = self.search(question, k=k)
        if not evidence:
            return {
                "status": "abstain",
                "message": (
                    "I couldn't find sufficiently relevant evidence in the committed project "
                    "documents. Try a more specific question or inspect the documentation index."
                ),
                "evidence": [],
            }
        return {
            "status": "answered",
            "message": (
                "Here are the most relevant passages from the repository. These are source "
                "excerpts, not independently verified claims; open the cited section for context."
            ),
            "evidence": evidence,
        }


def build_assistant(root: Path | None = None) -> ProjectAssistant:
    return ProjectAssistant(load_passages(root))
