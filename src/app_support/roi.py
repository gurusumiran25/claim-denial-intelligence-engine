"""Review-queue economics on a weighted claim sample.

Each sample claim stands for `weight` real claims, so dollars and counts are scaled back up. Results
are reported per 100,000 claims scored. Review cost and fix rate are assumptions, not measurements.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

PER = 100_000


def select_queue(score: np.ndarray, weight: np.ndarray, share: float) -> np.ndarray:
    """Boolean mask of the highest-score claims that together weigh `share` of all claims."""
    order = np.argsort(-score, kind="stable")
    cum = np.cumsum(weight[order])
    k = int(np.searchsorted(cum, share * weight.sum(), side="left")) + 1
    mask = np.zeros(len(score), dtype=bool)
    mask[order[:k]] = True
    return mask


def queue_metrics(
    df: pd.DataFrame,
    review_share: float,
    review_cost: float,
    fix_rate: float,
    rank: str = "expected_loss",
) -> dict:
    """Results of reviewing the top `review_share` of claims (ranked by probability or loss)."""
    w = df["weight"].to_numpy(dtype="float64")
    y = df["is_denied"].to_numpy()
    amount = df["amount"].to_numpy(dtype="float64")
    p = df["p_model"].to_numpy(dtype="float64")
    score = p * amount if rank == "expected_loss" else p
    mask = select_queue(score, w, review_share)
    scale = PER / w.sum()
    denied_dollars = float((w * amount * y).sum())
    caught = float((w * amount * y)[mask].sum())
    reviewed = float(w[mask].sum())
    return {
        "claims_reviewed": reviewed * scale,
        "denied_dollars_total": denied_dollars * scale,
        "denied_dollars_caught": caught * scale,
        "share_of_denied_dollars_caught": caught / denied_dollars if denied_dollars else 0.0,
        "precision": float((w * y)[mask].sum() / reviewed) if reviewed else 0.0,
        "review_cost_total": review_cost * reviewed * scale,
        "net_benefit": (fix_rate * caught - review_cost * reviewed) * scale,
    }


def gains_curve(df: pd.DataFrame, rank: str = "expected_loss", points: int = 50) -> pd.DataFrame:
    w = df["weight"].to_numpy(dtype="float64")
    y = df["is_denied"].to_numpy()
    amount = df["amount"].to_numpy(dtype="float64")
    p = df["p_model"].to_numpy(dtype="float64")
    score = p * amount if rank == "expected_loss" else p
    order = np.argsort(-score, kind="stable")
    cum_claims = np.cumsum(w[order]) / w.sum()
    cum_dollars = np.cumsum((w * amount * y)[order])
    cum_dollars = cum_dollars / cum_dollars[-1] if cum_dollars[-1] > 0 else cum_dollars
    xs = np.linspace(0, 1, points + 1)
    ys = np.interp(xs, np.r_[0.0, cum_claims], np.r_[0.0, cum_dollars])
    return pd.DataFrame({"share_reviewed": xs, "share_denied_dollars": ys, "ranking": rank})


def best_share(
    df: pd.DataFrame, review_cost: float, fix_rate: float, shares: np.ndarray
) -> tuple[float, float]:
    """The review share with the highest net benefit, and that net benefit."""
    best = max(
        ((s, queue_metrics(df, s, review_cost, fix_rate)["net_benefit"]) for s in shares),
        key=lambda t: t[1],
    )
    return float(best[0]), float(best[1])


def sensitivity_grid(
    df: pd.DataFrame, costs: list[float], fix_rates: list[float], shares: np.ndarray
) -> pd.DataFrame:
    """For every (review cost, fix rate): best review share and net benefit per 100,000 claims."""
    rows = []
    for c in costs:
        for f in fix_rates:
            share, net = best_share(df, c, f, shares)
            rows.append(
                {"review_cost": c, "fix_rate": f, "best_review_share": share, "net_benefit": net}
            )
    return pd.DataFrame(rows)
