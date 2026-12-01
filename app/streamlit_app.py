"""Home page. Start the app with:  streamlit run app/streamlit_app.py"""
# ruff: noqa: E501

import common
import streamlit as st

from src.app_support import data as D

d = common.setup("Claim Denial Intelligence Engine")
manifest = D.load_manifest(d)

st.markdown(
    """
**What this does.** It scores healthcare claims for denial risk *before* they are submitted, ranks the
review queue by expected dollar loss, explains why a claim looks risky, shows which fix would help most,
finds the root causes of denials, and drafts a cited appeal or a corrected-claim memo.

**Pages**
- **Overview**: denial rate, dollars and trends
- **Risk queue**: ranked claims with explanations, what-if fixes and reviewer feedback
- **Root causes**: where denied dollars come from and who can prevent them
- **Model and drift**: accuracy, calibration and monthly drift with retrain triggers
- **ROI simulator**: review capacity, review cost and fix rate
- **Appeal copilot**: cited letters built only from the claim's facts and public policy summaries
"""
)
c1, c2, c3 = st.columns(3)
c1.metric("Claims represented", f"{manifest.get('source_rows', 0):,}")
c2.metric("Claims in this demo sample", f"{manifest.get('sample_rows', 0):,}")
c3.metric("Model version", manifest.get("model_version", "unknown"))
st.info(
    "The sample is drawn evenly by month and each claim carries a weight, so totals are scaled back up. "
    "Policy notes are paraphrased summaries of public Medicare guidance; check the sources before relying on them."
)
