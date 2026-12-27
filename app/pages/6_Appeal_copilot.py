# ruff: noqa: E501
import common
import streamlit as st

from src.rag.appeal import draft
from src.rag.conditions import normalize_facts
from src.rag.knowledge import load_notes, load_playbook
from src.rag.retriever import PolicyRetriever

d = common.setup("Appeal copilot", "✉️")
df = common.sample(str(d))


@st.cache_resource(show_spinner=False)
def knowledge():
    notes = load_notes()
    return load_playbook(), PolicyRetriever(notes)


playbook, retriever = knowledge()
denied = df[(df["is_denied"] == 1) & df["carc_code"].isin(playbook)]
reason = st.selectbox(
    "Denial reason",
    sorted(denied["carc_code"].unique()),
    format_func=lambda c: f"{c}: {playbook[c]['title']}",
)
pool = denied[denied["carc_code"] == reason].sort_values("amount", ascending=False).head(50)
claim_id = st.selectbox("Claim", pool["claim_id"].tolist())
row = pool[pool["claim_id"] == claim_id].iloc[0]

facts = normalize_facts(
    {
        "claim_id": row["claim_id"],
        "claim_type": row["claim_type"],
        "from_dt": str(row["from_dt"])[:10],
        "amount": row["amount"],
        "days_to_file": row["days_to_file"],
        "auth_required": row["auth_required"],
        "auth_on_file": row["auth_on_file"],
        "coverage_active": row["coverage_active"],
        "n_lines": row["n_lines"],
        "procedure_unknown": row["procedure_unknown"],
    }
)
if facts["coverage_active"] is None:
    st.warning(
        "Coverage status is unknown in the available data. Confirm eligibility before "
        "using coverage as an appeal argument."
    )

st.subheader("Evidence you actually have")
st.caption(
    "The copilot never assumes these. Tick only what really exists; each one unlocks an argument."
)
c1, c2 = st.columns(2)
facts["documentation_available"] = c1.checkbox("Supporting medical records are on hand")
facts["exception_documented"] = c1.checkbox("A filing-limit exception is documented")
facts["modifier_documented"] = c2.checkbox("A distinct-service modifier is documented")
facts["eligibility_confirmed_active"] = c2.checkbox(
    "An eligibility response shows coverage on the service date"
)

result = draft(facts, reason, retriever, playbook)
st.subheader(f"Recommendation: {result.recommendation}")
if result.warnings:
    for w in result.warnings:
        st.warning(w)
label = "Draft letter" if result.document_type == "letter" else "Memo"
text = st.text_area(label, value=result.document, height=480)
st.download_button("Download", data=text, file_name=f"{reason}_{claim_id}.txt", mime="text/plain")

left, right = st.columns(2)
with left:
    st.markdown("**Policy notes cited**")
    if not result.citations:
        st.write("None.")
    for c in result.citations:
        st.markdown(f"- {c['title']} ([source]({c['urls'][0]}))")
with right:
    st.markdown("**Staff checklist**")
    for item in result.checklist:
        st.markdown(f"- {item}")
if result.arguments_skipped:
    with st.expander("Arguments not used, and why"):
        for s in result.arguments_skipped:
            st.write(f"{s['id']}: {s['reason']}")
st.caption(
    "Letters are built only from the claim's facts and paraphrased public Medicare guidance. Check the payer's own terms."
)
