"""Offline Q&A over the repository documentation."""
import streamlit as st

from src.project_assistant import build_assistant

st.set_page_config(
    page_title="Ask the project | Claim Denial Engine",
    page_icon="📚",
    layout="wide",
)
st.title("Ask the project")
st.caption(
    "Offline, evidence-first Q&A over the committed README, architecture, model card, "
    "decision log, runbook and evaluation reports. No LLM, API key or network call."
)
st.info(
    "This assistant retrieves and quotes repository passages; it does not generate answers "
    "from an LLM. Every result includes its source file and section. If the documents do not "
    "contain enough evidence, it abstains."
)


@st.cache_resource(show_spinner="Indexing project documentation…")
def assistant():
    return build_assistant()


with st.form("project_question"):
    question = st.text_input(
        "Ask a question about the project",
        placeholder="Why did we rank claims by expected loss instead of probability?",
    )
    submitted = st.form_submit_button("Search project evidence", type="primary")

st.markdown("**Try asking**")
examples = [
    "How did the project prevent data leakage?",
    "What are the LightGBM test metrics?",
    "Why are denial labels simulated?",
    "What is the API and how do I run it?",
    "What are the limitations of the appeal copilot?",
]
cols = st.columns(len(examples))
for col, example in zip(cols, examples, strict=True):
    with col:
        if st.button(example, use_container_width=True):
            question = example
            submitted = True

if submitted:
    if not question.strip():
        st.warning("Enter a question first.")
    else:
        result = assistant().answer(question)
        if result["status"] == "abstain":
            st.warning(result["message"])
        else:
            st.success(result["message"])
            for number, item in enumerate(result["evidence"], start=1):
                passage = item.passage
                heading = (
                    f"{number}. {passage.heading} · {passage.source} · "
                    f"relevance {item.score:.3f}"
                )
                with st.expander(heading, expanded=number == 1):
                    st.markdown(passage.text)
                    st.caption(
                        f"Source: {passage.source} · section: {passage.heading}"
                    )

st.divider()
st.caption(
    "Retrieval uses local TF-IDF over Markdown documentation. Relevance scores are ranking "
    "signals, not probabilities or measures of factual correctness."
)
