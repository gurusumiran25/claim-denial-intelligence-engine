# ruff: noqa: E501
import common
import pandas as pd
import streamlit as st

from src.app_support import charts
from src.app_support import data as D
from src.monitoring.drift import PSI_ALERT, monthly_summary, retrain_signals

d = common.setup("Model quality and drift", "🎯")
df = common.sample(str(d))
FEATURES = ["days_to_file", "amount_log", "n_lines", "provider_denial_rate_smoothed"]

st.subheader("How well it works (test period, Jul to Dec 2010)")
metrics = common.report_csv(str(d), "metrics_table.csv")
if metrics is not None:
    test = metrics[metrics["split"] == "test"].drop(columns="split")
    st.dataframe(test.round(4), hide_index=True)
    st.caption(
        "The oracle uses the true simulated probability, so it is an upper bound no model can reach."
    )
cols = st.columns(2)
for i, name in enumerate(["roc_pr.png", "calibration.png", "gains.png", "shap_bar.png"]):
    image = D.image_path(d, f"figures/{name}")
    if image:
        cols[i % 2].image(str(image))
shap = D.image_path(d, "figures/shap_summary.png")
if shap:
    st.image(str(shap), caption="Feature effects (red = high value, blue = low)", width=520)


@st.cache_data(show_spinner=False)
def drift(path: str):
    frame = common.sample(path)
    summary = monthly_summary(frame, frame["split"] == "train", FEATURES)
    return summary, retrain_signals(summary, FEATURES)


summary, signals = drift(str(d))
summary["month"] = pd.to_datetime(summary["month"])
st.subheader("Retrospective drift analysis (demo sample)")
st.info(
    "This page analyzes the bundled historical synthetic sample. It is not a live production "
    "monitor, does not ingest live payer outcomes, and does not automatically retrain or alert an operator."
)
st.caption(
    "Training months (2008 and 2009) are in-sample, so judge calibration on 2010. "
    f"PSI above {PSI_ALERT} (dashed line) means a feature has shifted a lot."
)
rates = summary.melt(
    id_vars="month",
    value_vars=["denial_rate", "mean_predicted"],
    var_name="series",
    value_name="rate",
)
st.altair_chart(charts.monthly_line(rates, "rate", "Rate", color="series"), width="stretch")
st.altair_chart(charts.psi_lines(summary, FEATURES), width="stretch")

st.subheader("Retrain triggers")
st.markdown(
    "- Calibration gap above 1 percentage point in a month\n"
    f"- Any feature PSI at or above {PSI_ALERT}\n"
    "- A recent labeled window where PR-AUC falls by more than 0.03 (needs fresh labels)"
)
flagged = signals[signals["retrain_review"]]
if flagged.empty:
    st.success(
        "No month crosses the configured retrospective trigger in this demo sample; this does not establish live service health."
    )
else:
    st.warning(
        f"{len(flagged)} month(s) cross a retrospective trigger in the demo sample and would warrant investigation in a governed monitoring workflow."
    )
    st.dataframe(flagged, hide_index=True)
