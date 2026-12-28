"""Reviewer feedback storage with CSV compatibility and SQLite support.

SQLite improves local concurrency and queryability. Hosted deployments still need a
persistent mounted volume (FEEDBACK_PATH) to survive container replacement.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

COLUMNS = ["timestamp", "claim_id", "risk_band", "probability", "verdict", "reviewer_note"]
VERDICTS = ("correct_alert", "false_alarm")


def _validate(claim_id: str, probability: float, verdict: str) -> None:
    if not str(claim_id).strip():
        raise ValueError("claim_id must not be blank")
    if verdict not in VERDICTS:
        raise ValueError(f"verdict must be one of {VERDICTS}")
    if not 0 <= float(probability) <= 1:
        raise ValueError("probability must be between 0 and 1")


def _is_sqlite(path: Path) -> bool:
    return path.suffix.lower() in {".db", ".sqlite", ".sqlite3"}


def _connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.execute(
        """CREATE TABLE IF NOT EXISTS reviewer_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            claim_id TEXT NOT NULL,
            risk_band TEXT NOT NULL,
            probability REAL NOT NULL CHECK(probability >= 0 AND probability <= 1),
            verdict TEXT NOT NULL CHECK(verdict IN ('correct_alert', 'false_alarm')),
            reviewer_note TEXT NOT NULL DEFAULT ''
        )"""
    )
    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_feedback_claim_timestamp "
        "ON reviewer_feedback(claim_id, timestamp, id)"
    )
    return connection


def append_feedback(
    path: Path, claim_id: str, risk_band: str, probability: float, verdict: str, note: str = ""
) -> None:
    _validate(claim_id, probability, verdict)
    timestamp = datetime.now(UTC).isoformat(timespec="microseconds")
    if _is_sqlite(path):
        with closing(_connect(path)) as connection:
            with connection:
                connection.execute(
                    """INSERT INTO reviewer_feedback
                    (timestamp, claim_id, risk_band, probability, verdict, reviewer_note)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        timestamp,
                        str(claim_id),
                        str(risk_band),
                        float(probability),
                        verdict,
                        str(note),
                    ),
                )
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    row = pd.DataFrame(
        [[timestamp, claim_id, risk_band, probability, verdict, note]], columns=COLUMNS
    )
    row.to_csv(path, mode="a", header=not path.exists(), index=False)


def load_feedback(path: Path) -> pd.DataFrame:
    if _is_sqlite(path):
        if not path.exists():
            return pd.DataFrame(columns=COLUMNS)
        with closing(_connect(path)) as connection:
            df = pd.read_sql_query(
                "SELECT timestamp, claim_id, risk_band, probability, verdict, reviewer_note "
                "FROM reviewer_feedback ORDER BY timestamp, id",
                connection,
            )
    else:
        if not path.exists():
            return pd.DataFrame(columns=COLUMNS)
        df = pd.read_csv(path)
    return (
        df.sort_values("timestamp").drop_duplicates("claim_id", keep="last").reset_index(drop=True)
    )


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize reviewer verdicts; this is not model precision until outcomes are adjudicated."""
    if df.empty:
        return pd.DataFrame(columns=["risk_band", "reviewed", "correct_alerts", "precision"])
    g = df.groupby("risk_band").agg(
        reviewed=("claim_id", "size"),
        correct_alerts=("verdict", lambda v: int((v == "correct_alert").sum())),
    )
    g["precision"] = g["correct_alerts"] / g["reviewed"]
    return g.reset_index()
