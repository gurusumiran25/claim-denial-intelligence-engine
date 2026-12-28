# ruff: noqa: E501
import os
from pathlib import Path

import common
import pandas as pd
import streamlit as st

from src.app_support import charts, feedback
from src.serving.model_store import risk_band, to_frame, top_drivers
from src.serving.whatif import what_if

d = common.setup("Risk queue", "🧭")
df = common.sample(str(d))
bundle = common.bundle(str(d))
ORDER = ["low", "medium", "high"]

with st.sidebar:
    split = st.selectbox(
        "Period",
        ["test", "valid", "train"],
        index=0,
        help="test = Jul to Dec 2010, never seen by the model",
    )
    types = st.multiselect(
        "Claim types", sorted(df["claim_type"].unique()), default=sorted(df["claim_type"].unique())
    )
    min_band = st.selectbox("Minimum risk band", ORDER, index=1)
    top_n = st.slider("Queue size", 10, 200, 50)

view = df[(df["split"] == split) & df["claim_type"].isin(types)].copy()
view["expected_loss"] = view["p_model"] * view["amount"]
view["risk_band"] = view["p_model"].apply(lambda p: risk_band(p, bundle.base_rate))
view = view[view["risk_band"].map(ORDER.index) >= ORDER.index(min_band)]
queue = view.sort_values("expected_loss", ascending=False).head(top_n)
if queue.empty:
    st.warning("No claims match these filters.")
    st.stop()

st.caption("Claims are ranked by expected loss = predicted denial probability x claim amount.")
shown = queue[["claim_id", "claim_type", "amount", "p_model", "expected_loss", "risk_band"]].copy()
shown["risk_%"] = (shown.pop("p_model") * 100).round(1)
st.dataframe(shown, hide_index=True)

labels = dict(zip(queue["claim_id"], queue["expected_loss"], strict=True))
claim_id = st.selectbox(
    "Open a claim", list(labels), format_func=lambda c: f"{c}  (expected loss ${labels[c]:,.0f})"
)
row = queue[queue["claim_id"] == claim_id].iloc[0]
features = {f: (None if pd.isna(row[f]) else row[f]) for f in bundle.features}

left, right = st.columns(2)
with left:
    st.subheader("Why this score")
    c1, c2, c3 = st.columns(3)
    c1.metric("Denial risk", f"{row['p_model']:.1%}")
    c2.metric("Risk band", row["risk_band"])
    c3.metric("Expected loss", f"${row['expected_loss']:,.0f}")
    drivers = top_drivers(bundle, to_frame([features], bundle), 6)[0]
    st.altair_chart(charts.drivers_bar(drivers), width="stretch")
    with st.expander("Hindsight (demo only: a real queue would not know this)"):
        outcome = f"denied ({row['carc_code']})" if row["is_denied"] == 1 else "paid"
        st.write(f"In the simulated data this claim was **{outcome}**.")

with right:
    st.subheader("What would help")
    result = what_if(bundle, features)
    if not result["scenarios"]:
        st.write("No applicable fixes: nothing on this claim can be improved before submission.")
    else:
        table = pd.DataFrame(result["scenarios"])[["label", "probability", "change_in_probability"]]
        table["probability"] = (table["probability"] * 100).round(1)
        table["change_in_probability"] = (table["change_in_probability"] * 100).round(1)
        st.dataframe(
            table.rename(
                columns={
                    "label": "Fix",
                    "probability": "Risk after (%)",
                    "change_in_probability": "Change (points)",
                }
            ),
            hide_index=True,
        )
        st.caption("Model estimates under the simulated rules, not guarantees about a real payer.")

st.subheader("Reviewer feedback")
path = Path(os.getenv("FEEDBACK_PATH", "feedback/feedback.sqlite3"))
note = st.text_input("Note (optional)", key="fb_note")
b1, b2 = st.columns(2)
if b1.button("Correct alert"):
    feedback.append_feedback(
        path, claim_id, row["risk_band"], float(row["p_model"]), "correct_alert", note
    )
    st.success("Saved.")
if b2.button("False alarm"):
    feedback.append_feedback(
        path, claim_id, row["risk_band"], float(row["p_model"]), "false_alarm", note
    )
    st.success("Saved.")
summary = feedback.summarize(feedback.load_feedback(path))
if summary.empty:
    st.caption(
        "No feedback yet. Feedback is stored locally. Configure FEEDBACK_PATH on a persistent mounted volume to retain it across redeploys."
    )
else:
    st.dataframe(summary, hide_index=True)

st.caption(
    "Reviewer verdict summaries are not adjudicated model precision. SQLite improves local storage, but hosted deployments need a persistent volume configured through FEEDBACK_PATH; otherwise records may be lost on redeploy."
)
