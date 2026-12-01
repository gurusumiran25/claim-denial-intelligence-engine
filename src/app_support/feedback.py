"""Reviewer feedback loop: record whether an alert was right, and track precision over time.

Feedback is appended to a local CSV (no service needed). On a hosted demo the file is temporary.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

COLUMNS = ["timestamp", "claim_id", "risk_band", "probability", "verdict", "reviewer_note"]
VERDICTS = ("correct_alert", "false_alarm")


def append_feedback(
    path: Path, claim_id: str, risk_band: str, probability: float, verdict: str, note: str = ""
) -> None:
    if verdict not in VERDICTS:
        raise ValueError(f"verdict must be one of {VERDICTS}")
    path.parent.mkdir(parents=True, exist_ok=True)
    row = pd.DataFrame(
        [
            [
                datetime.now().isoformat(timespec="seconds"),
                claim_id,
                risk_band,
                probability,
                verdict,
                note,
            ]
        ],
        columns=COLUMNS,
    )
    row.to_csv(path, mode="a", header=not path.exists(), index=False)


def load_feedback(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(columns=COLUMNS)
    df = pd.read_csv(path)
    # keep the latest verdict per claim, so a reviewer can change their mind
    return (
        df.sort_values("timestamp").drop_duplicates("claim_id", keep="last").reset_index(drop=True)
    )


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """Realized precision of alerts by risk band."""
    if df.empty:
        return pd.DataFrame(columns=["risk_band", "reviewed", "correct_alerts", "precision"])
    g = df.groupby("risk_band").agg(
        reviewed=("claim_id", "size"),
        correct_alerts=("verdict", lambda v: int((v == "correct_alert").sum())),
    )
    g["precision"] = g["correct_alerts"] / g["reviewed"]
    return g.reset_index()
