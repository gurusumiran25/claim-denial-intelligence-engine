"""Where the app finds its data: a self-contained `demo/` folder (see make_demo_bundle)."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd

BANDS = ["low", "medium", "high"]


def data_dir() -> Path:
    return Path(os.getenv("APP_DATA_DIR", "demo"))


def is_ready(d: Path) -> bool:
    return (d / "claims_sample.parquet").exists() and (d / "model" / "lgbm_denial.txt").exists()


def load_sample(d: Path) -> pd.DataFrame:
    df = pd.read_parquet(d / "claims_sample.parquet")
    df["from_dt"] = pd.to_datetime(df["from_dt"])
    df["month"] = df["from_dt"].dt.to_period("M").dt.to_timestamp()
    return df


def load_csv(d: Path, relative: str) -> pd.DataFrame | None:
    path = d / "reports" / relative
    return pd.read_csv(path) if path.exists() else None


def load_manifest(d: Path) -> dict:
    path = d / "manifest.json"
    return json.loads(path.read_text()) if path.exists() else {}


def image_path(d: Path, relative: str) -> Path | None:
    path = d / "reports" / relative
    return path if path.exists() else None
