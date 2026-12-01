import numpy as np
import pandas as pd
import pytest

from src.monitoring.drift import monthly_summary, psi, retrain_signals


def test_psi_is_zero_for_same_distribution_and_large_for_shift():
    rng = np.random.default_rng(0)
    a, b = rng.normal(0, 1, 20000), rng.normal(0, 1, 20000)
    assert psi(a, b) < 0.02
    assert psi(a, rng.normal(1.5, 1, 20000)) > 0.5
    assert np.isnan(psi(np.array([]), b))


def test_psi_ignores_missing_values():
    rng = np.random.default_rng(1)
    a = rng.normal(0, 1, 5000)
    b = np.where(rng.random(5000) < 0.1, np.nan, rng.normal(0, 1, 5000))
    assert psi(a, b) < 0.05


def _frame(shift_after: str | None = None):
    rng = np.random.default_rng(2)
    n = 6000
    months = pd.Timestamp("2009-01-01") + pd.to_timedelta(rng.integers(0, 360, n), unit="D")
    days = rng.lognormal(3, 0.9, n)
    if shift_after:
        days = np.where(months >= pd.Timestamp(shift_after), days * 3, days)
    p = np.full(n, 0.10)
    y = (rng.random(n) < 0.10).astype(int)
    return pd.DataFrame(
        {"from_dt": months, "days_to_file": days, "p_model": p, "is_denied": y, "weight": 1.0}
    )


def test_monthly_summary_and_signals_flag_a_real_shift():
    df = _frame(shift_after="2009-09-01")
    ref = pd.to_datetime(df["from_dt"]) < pd.Timestamp("2009-06-01")
    summ = monthly_summary(df, ref, ["days_to_file"])
    assert {"month", "denial_rate", "calibration_gap", "psi_days_to_file"} <= set(summ.columns)
    sig = retrain_signals(summ, ["days_to_file"]).set_index("month")
    assert sig.loc["2009-03", "psi_status"] == "ok"
    assert sig.loc["2009-11", "psi_status"] == "alert" and bool(
        sig.loc["2009-11", "retrain_review"]
    )


def test_calibration_gap_triggers_review():
    df = _frame()
    df["p_model"] = 0.25  # model badly over-predicts
    ref = pd.to_datetime(df["from_dt"]) < pd.Timestamp("2009-04-01")
    sig = retrain_signals(monthly_summary(df, ref, ["days_to_file"]), ["days_to_file"])
    assert sig["calibration_alert"].all()
    assert summ_gap(df, ref) == pytest.approx(0.15, abs=0.03)


def summ_gap(df, ref):
    s = monthly_summary(df, ref, ["days_to_file"])
    return float(s["calibration_gap"].mean())
