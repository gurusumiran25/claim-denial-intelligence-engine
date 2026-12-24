"""Altair chart builders for the Streamlit app. Each returns a chart and needs no Streamlit."""

from __future__ import annotations

import altair as alt
import pandas as pd


def monthly_line(df: pd.DataFrame, y: str, title: str, color: str | None = None) -> alt.Chart:
    enc = {"x": alt.X("month:T", title="Service month"), "y": alt.Y(f"{y}:Q", title=title)}
    if color:
        enc["color"] = alt.Color(f"{color}:N")
    return alt.Chart(df).mark_line(point=True).encode(**enc).properties(height=300)


def bar(df: pd.DataFrame, x: str, y: str, title: str, color: str | None = None) -> alt.Chart:
    enc = {"x": alt.X(f"{x}:N", sort="-y", title=None), "y": alt.Y(f"{y}:Q", title=title)}
    if color:
        enc["color"] = alt.Color(f"{color}:N")
    return alt.Chart(df).mark_bar().encode(**enc).properties(height=300)


def pareto(par: pd.DataFrame) -> alt.LayerChart:
    base = alt.Chart(par).encode(x=alt.X("carc_code:N", sort=None, title="Denial reason"))
    bars = base.mark_bar().encode(y=alt.Y("denied_dollars:Q", title="Denied dollars"))
    line = base.mark_line(point=True, color="#dd8452").encode(
        y=alt.Y("cum_dollars_share:Q", title="Cumulative share", axis=alt.Axis(format="%"))
    )
    return alt.layer(bars, line).resolve_scale(y="independent").properties(height=320)


def share_comparison(par: pd.DataFrame) -> alt.Chart:
    long = par.melt(
        id_vars="carc_code",
        value_vars=["claims_share", "dollars_share"],
        var_name="measure",
        value_name="share",
    )
    return (
        alt.Chart(long)
        .mark_bar()
        .encode(
            x=alt.X("carc_code:N", sort=None, title="Denial reason"),
            y=alt.Y("share:Q", axis=alt.Axis(format="%"), title="Share of denials"),
            color=alt.Color("measure:N"),
            xOffset="measure:N",
        )
        .properties(height=300)
    )


def reason_mix(mix: pd.DataFrame) -> alt.Chart:
    long = mix.melt(id_vars="month", var_name="reason", value_name="denied_claims")
    long["month"] = pd.to_datetime(long["month"])
    return (
        alt.Chart(long)
        .mark_area()
        .encode(x=alt.X("month:T", title="Service month"), y="denied_claims:Q", color="reason:N")
        .properties(height=300)
    )


def gains(curves: pd.DataFrame) -> alt.Chart:
    diag = pd.DataFrame(
        {"share_reviewed": [0, 1], "share_denied_dollars": [0, 1], "ranking": "random"}
    )
    return (
        alt.Chart(pd.concat([curves, diag]))
        .mark_line()
        .encode(
            x=alt.X(
                "share_reviewed:Q", axis=alt.Axis(format="%"), title="Share of claims reviewed"
            ),
            y=alt.Y(
                "share_denied_dollars:Q", axis=alt.Axis(format="%"), title="Denied dollars caught"
            ),
            color="ranking:N",
        )
        .properties(height=300)
    )


def drivers_bar(drivers: list[dict]) -> alt.Chart:
    df = pd.DataFrame(drivers)
    df["label"] = df["feature"] + " = " + df["value"].fillna("missing")
    df["direction"] = df["shap"].apply(lambda v: "raises risk" if v > 0 else "lowers risk")
    return (
        alt.Chart(df)
        .mark_bar()
        .encode(
            y=alt.Y("label:N", sort=alt.EncodingSortField("shap", order="descending"), title=None),
            x=alt.X("shap:Q", title="Effect on risk (log-odds)"),
            color=alt.Color(
                "direction:N",
                scale=alt.Scale(
                    domain=["raises risk", "lowers risk"],
                    range=["#c44e52", "#55a868"],
                ),
            ),
        )
        .properties(height=220)
    )


def psi_lines(summary: pd.DataFrame, features: list[str]) -> alt.LayerChart:
    cols = [f"psi_{f}" for f in features]
    long = summary.melt(id_vars="month", value_vars=cols, var_name="feature", value_name="psi")
    long["month"] = pd.to_datetime(long["month"])
    lines = alt.Chart(long).mark_line(point=True).encode(x="month:T", y="psi:Q", color="feature:N")
    rule = (
        alt.Chart(pd.DataFrame({"y": [0.2]}))
        .mark_rule(strokeDash=[4, 4], color="red")
        .encode(y="y:Q")
    )
    return alt.layer(lines, rule).properties(height=280)


def sensitivity_heatmap(grid: pd.DataFrame) -> alt.Chart:
    return (
        alt.Chart(grid)
        .mark_rect()
        .encode(
            x=alt.X("fix_rate:O", title="Share of caught denials fixed"),
            y=alt.Y("review_cost:O", title="Review cost per claim ($)"),
            color=alt.Color("net_benefit:Q", title="Net benefit per 100k claims"),
            tooltip=["review_cost", "fix_rate", "best_review_share", "net_benefit"],
        )
        .properties(height=260)
    )
