import numpy as np
import pandas as pd
import pytest

from src.app_support import feedback, roi


def sample(n=4000, seed=0):
    rng = np.random.default_rng(seed)
    amount = rng.lognormal(5, 1, n).round(2) + 10
    p = rng.beta(1, 9, n)
    y = (rng.random(n) < p).astype(int)
    return pd.DataFrame({"amount": amount, "p_model": p, "is_denied": y, "weight": 1.0})


def test_queue_selects_the_requested_share_and_beats_random():
    df = sample()
    m = roi.queue_metrics(df, 0.10, review_cost=5, fix_rate=0.5)
    assert m["claims_reviewed"] == pytest.approx(10_000, rel=0.01)
    assert m["share_of_denied_dollars_caught"] > 0.10
    assert m["net_benefit"] == pytest.approx(
        0.5 * m["denied_dollars_caught"] - 5 * m["claims_reviewed"]
    )


def test_expected_loss_ranking_catches_more_dollars_than_probability_ranking():
    df = sample()
    a = roi.queue_metrics(df, 0.1, 5, 0.5, rank="expected_loss")["denied_dollars_caught"]
    b = roi.queue_metrics(df, 0.1, 5, 0.5, rank="probability")["denied_dollars_caught"]
    assert a > b


def test_weights_scale_results_back_up():
    df = sample()
    heavy = df.assign(weight=np.where(df["p_model"] > 0.2, 5.0, 1.0))
    base = roi.queue_metrics(df, 0.1, 5, 0.5)
    weighted = roi.queue_metrics(heavy, 0.1, 5, 0.5)
    assert weighted["denied_dollars_total"] != pytest.approx(base["denied_dollars_total"], rel=0.01)
    assert weighted["claims_reviewed"] == pytest.approx(10_000, rel=0.02)


def test_gains_curve_and_sensitivity_grid():
    df = sample()
    g = roi.gains_curve(df)
    assert g["share_denied_dollars"].iloc[0] == 0 and g["share_denied_dollars"].iloc[
        -1
    ] == pytest.approx(1)
    assert g["share_denied_dollars"].is_monotonic_increasing
    grid = roi.sensitivity_grid(df, [2, 20], [0.3, 0.7], np.array([0.02, 0.05, 0.1, 0.2, 0.4]))
    assert len(grid) == 4
    cheap = grid[(grid.review_cost == 2) & (grid.fix_rate == 0.7)].iloc[0]
    costly = grid[(grid.review_cost == 20) & (grid.fix_rate == 0.3)].iloc[0]
    assert cheap["net_benefit"] > costly["net_benefit"]
    assert cheap["best_review_share"] >= costly["best_review_share"]


def test_feedback_roundtrip_and_latest_verdict_wins(tmp_path):
    path = tmp_path / "fb" / "feedback.csv"
    assert feedback.load_feedback(path).empty
    feedback.append_feedback(path, "C1", "high", 0.6, "correct_alert")
    feedback.append_feedback(path, "C2", "high", 0.5, "false_alarm", "member was covered")
    feedback.append_feedback(path, "C3", "medium", 0.2, "correct_alert")
    feedback.append_feedback(path, "C2", "high", 0.5, "correct_alert")  # changed mind
    df = feedback.load_feedback(path)
    assert len(df) == 3 and df.set_index("claim_id").loc["C2", "verdict"] == "correct_alert"
    s = feedback.summarize(df).set_index("risk_band")
    assert s.loc["high", "precision"] == 1.0 and s.loc["medium", "reviewed"] == 1
    with pytest.raises(ValueError):
        feedback.append_feedback(path, "C9", "low", 0.1, "maybe")



def test_sqlite_feedback_persists_and_latest_verdict_wins(tmp_path):
    path = tmp_path / "feedback" / "feedback.sqlite3"
    feedback.append_feedback(path, "C1", "high", 0.7, "false_alarm", "first review")
    feedback.append_feedback(path, "C1", "high", 0.7, "correct_alert", "review corrected")
    feedback.append_feedback(path, "C2", "medium", 0.3, "correct_alert")
    loaded = feedback.load_feedback(path)
    assert len(loaded) == 2
    assert loaded.set_index("claim_id").loc["C1", "verdict"] == "correct_alert"
    assert feedback.summarize(loaded).set_index("risk_band").loc["high", "precision"] == 1.0


def test_feedback_rejects_invalid_probability(tmp_path):
    with pytest.raises(ValueError, match="probability"):
        feedback.append_feedback(tmp_path / "feedback.sqlite3", "C1", "high", 1.2, "correct_alert")
