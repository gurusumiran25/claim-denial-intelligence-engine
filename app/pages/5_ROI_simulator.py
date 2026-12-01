# ruff: noqa: E501
import common
import numpy as np
import pandas as pd
import streamlit as st

from src.app_support import charts, roi

d = common.setup("ROI simulator", "💰")
df = common.sample(str(d))
test = df[df["split"] == "test"].reset_index(drop=True)

with st.sidebar:
    share = st.slider("Share of claims reviewed", 1, 30, 10, format="%d%%") / 100
    cost = st.slider("Review cost per claim ($)", 1, 100, 10)
    fix = st.slider("Share of caught denials that get fixed", 10, 90, 50, format="%d%%") / 100

st.caption(
    "Uses the test period (Jul to Dec 2010). Results are per 100,000 claims scored. "
    "Review cost and fix rate are assumptions you control, not measurements."
)
rows = []
for rank in ("expected_loss", "probability"):
    m = roi.queue_metrics(test, share, cost, fix, rank)
    rows.append(
        {
            "Ranking": "expected loss (probability x amount)"
            if rank == "expected_loss"
            else "probability only",
            "Claims reviewed": round(m["claims_reviewed"]),
            "Denied dollars caught": round(m["denied_dollars_caught"]),
            "Share of denied dollars": f"{m['share_of_denied_dollars_caught']:.1%}",
            "Precision": f"{m['precision']:.1%}",
            "Net benefit ($)": round(m["net_benefit"]),
        }
    )
st.dataframe(pd.DataFrame(rows), hide_index=True)
best = rows[0]["Net benefit ($)"]
if best <= 0:
    st.warning("At these settings the review cost is larger than the money recovered.")
else:
    st.success(
        f"Reviewing the top {share:.0%} by expected loss returns about ${best:,.0f} per 100,000 claims."
    )

curves = pd.concat([roi.gains_curve(test, "expected_loss"), roi.gains_curve(test, "probability")])
st.subheader("How quickly the queue finds the money")
st.altair_chart(charts.gains(curves), width="stretch")


@st.cache_data(show_spinner=False)
def grid(path: str) -> pd.DataFrame:
    frame = common.sample(path)
    frame = frame[frame["split"] == "test"].reset_index(drop=True)
    return roi.sensitivity_grid(
        frame,
        [2, 5, 10, 20, 40],
        [0.2, 0.35, 0.5, 0.65, 0.8],
        np.array([0.01, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30]),
    )


g = grid(str(d))
st.subheader("How sensitive is the answer to the assumptions?")
st.altair_chart(charts.sensitivity_heatmap(g), width="stretch")
st.caption(
    "Each cell uses the best review share for that cost and fix rate. Dark means a small or negative benefit."
)
with st.expander("Best review share for each assumption pair"):
    st.dataframe(g.round(3), hide_index=True)
