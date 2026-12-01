# ruff: noqa: E501
import common
import streamlit as st

from src.app_support import charts
from src.app_support import data as D

d = common.setup("Root causes", "🔎")
par = common.report_csv(str(d), "root_cause/pareto_overall.csv")
if par is None:
    st.info("Run `python -m src.analysis.root_cause`, then rebuild the demo folder.")
    st.stop()

st.subheader("Denial reasons by dollars")
st.altair_chart(charts.pareto(par), width="stretch")
st.caption(
    "Bars: denied dollars. Line: cumulative share. The top three reasons by dollars hold most of the money."
)

st.subheader("Counts and dollars rank reasons differently")
st.altair_chart(charts.share_comparison(par), width="stretch")
cats = common.report_csv(str(d), "root_cause/root_causes_by_category.csv")
if cats is not None:
    st.subheader("Who can prevent them")
    owners = cats.groupby("owner", as_index=False)["dollars_share"].sum()
    st.altair_chart(
        charts.bar(owners, "owner", "dollars_share", "Share of denied dollars"), width="stretch"
    )
    st.dataframe(cats, hide_index=True)

mix = common.report_csv(str(d), "root_cause/monthly_reason_mix.csv")
if mix is not None:
    st.subheader("Reason mix by month")
    st.altair_chart(charts.reason_mix(mix), width="stretch")

st.subheader("Providers")
excess = common.report_csv(str(d), "root_cause/provider_excess.csv")
top = common.report_csv(str(d), "root_cause/top_providers.csv")
c1, c2 = st.columns(2)
if top is not None:
    c1.markdown("**Largest denied dollars** (mostly volume and claim value)")
    c1.dataframe(top.head(10), hide_index=True)
if excess is not None:
    c2.markdown("**Largest excess denials** (adjusted for claim mix, 200+ claims)")
    c2.dataframe(excess.head(10), hide_index=True)
image = D.image_path(d, "root_cause/figures/provider_concentration.png")
if image:
    st.image(str(image), caption="A small share of providers holds most denied dollars", width=420)
