"""Drift and calibration monitoring: population stability index and month-by-month summaries."""

from __future__ import annotations

import numpy as np
import pandas as pd

PSI_WATCH = 0.10  # small shift: keep an eye on it
PSI_ALERT = 0.20  # large shift: investigate and consider retraining
CALIBRATION_GAP_ALERT = 0.01  # |mean predicted - observed denial rate| above this is a trigger
EPS = 1e-4


def psi(reference: np.ndarray, current: np.ndarray, bins: int = 10) -> float:
    """Population stability index of `current` against `reference` (reference quantile bins)."""
    ref = np.asarray(reference, dtype="float64")
    cur = np.asarray(current, dtype="float64")
    ref, cur = ref[~np.isnan(ref)], cur[~np.isnan(cur)]
    if len(ref) == 0 or len(cur) == 0:
        return float("nan")
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    if len(edges) < 3:
        return 0.0
    edges[0], edges[-1] = -np.inf, np.inf
    ref_share = np.histogram(ref, edges)[0] / len(ref)
    cur_share = np.histogram(cur, edges)[0] / len(cur)
    ref_share, cur_share = np.clip(ref_share, EPS, None), np.clip(cur_share, EPS, None)
    return float(np.sum((cur_share - ref_share) * np.log(cur_share / ref_share)))


def weighted_mean(values: np.ndarray, weights: np.ndarray) -> float:
    return float(np.average(values, weights=weights)) if len(values) else float("nan")


def monthly_summary(
    df: pd.DataFrame,
    reference_mask: pd.Series,
    drift_features: list[str],
    score_col: str = "p_model",
    target_col: str = "is_denied",
    weight_col: str = "weight",
) -> pd.DataFrame:
    """One row per month: volume, denial rate, mean score, calibration gap and PSI per feature.

    `reference_mask` marks the rows that define "normal" (the training period).
    """
    ref = df[reference_mask]
    month = pd.to_datetime(df["from_dt"]).dt.to_period("M").astype(str)
    rows = []
    for m, g in df.groupby(month):
        w = g[weight_col].to_numpy()
        row = {
            "month": m,
            "claims_estimated": float(w.sum()),
            "denial_rate": weighted_mean(g[target_col].to_numpy(), w),
            "mean_predicted": weighted_mean(g[score_col].to_numpy(), w),
        }
        row["calibration_gap"] = row["mean_predicted"] - row["denial_rate"]
        for f in drift_features:
            row[f"psi_{f}"] = psi(ref[f].to_numpy(), g[f].to_numpy())
        rows.append(row)
    return pd.DataFrame(rows)


def retrain_signals(summary: pd.DataFrame, drift_features: list[str]) -> pd.DataFrame:
    """Flag months that cross the calibration or PSI thresholds."""
    psi_cols = [f"psi_{f}" for f in drift_features]
    out = summary[["month"]].copy()
    out["calibration_alert"] = summary["calibration_gap"].abs() > CALIBRATION_GAP_ALERT
    out["max_psi"] = summary[psi_cols].max(axis=1)
    out["psi_status"] = np.where(
        out["max_psi"] >= PSI_ALERT, "alert", np.where(out["max_psi"] >= PSI_WATCH, "watch", "ok")
    )
    out["retrain_review"] = out["calibration_alert"] | (out["psi_status"] == "alert")
    return out
