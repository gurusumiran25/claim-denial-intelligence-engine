# ruff: noqa: E501
import common
import numpy as np
import pandas as pd
import streamlit as st

from src.app_support import charts

d = common.setup("Overview", "📈")
df = common.sample(str(d))

w = df["weight"].to_numpy()
denied = df["is_denied"].to_numpy()
amount = df["amount"].to_numpy()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Claims (estimated)", f"{w.sum():,.0f}")
c2.metric("Denial rate", f"{np.average(denied, weights=w):.1%}")
c3.metric("Denied dollars", f"${(w * amount * denied).sum() / 1e6:,.1f}M")
c4.metric("Share of dollars denied", f"{(w * amount * denied).sum() / (w * amount).sum():.1%}")

types = st.multiselect(
    "Claim types", sorted(df["claim_type"].unique()), default=sorted(df["claim_type"].unique())
)
view = df[df["claim_type"].isin(types)]


def weighted_rate(g: pd.DataFrame) -> float:
    return float(np.average(g["is_denied"], weights=g["weight"]))


monthly = (
    view.groupby(["month", "claim_type"])
    .apply(weighted_rate, include_groups=False)
    .rename("denial_rate")
    .reset_index()
)
st.subheader("Denial rate by month")
st.altair_chart(
    charts.monthly_line(monthly, "denial_rate", "Denial rate", color="claim_type"), width="stretch"
)

by_type = (
    view.groupby("claim_type")
    .apply(
        lambda g: pd.Series(
            {
                "claims_estimated": g["weight"].sum(),
                "denial_rate": weighted_rate(g),
                "denied_dollars": (g["weight"] * g["amount"] * g["is_denied"]).sum(),
            }
        ),
        include_groups=False,
    )
    .reset_index()
)
st.subheader("By claim type")
st.dataframe(
    by_type.style.format(
        {"claims_estimated": "{:,.0f}", "denial_rate": "{:.1%}", "denied_dollars": "${:,.0f}"}
    )
)
st.caption("Claim volume falls through 2010 in the source data, so later months are thinner.")
