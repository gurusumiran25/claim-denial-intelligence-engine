"""Build the small, self-contained `demo/` folder that the Streamlit app and the Docker image use.

Run from the project root after training:
    python -m src.serving.make_demo_bundle

It samples claims evenly across months, scores them with the trained model, attaches a sampling
weight so totals can be scaled back up, and copies the model and the report tables the app shows.
Nothing in `demo/` needs a cloud account or a database.
"""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import date
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from src.serving.model_store import load_bundle, predict_proba, to_frame
from src.training.features import FEATURES, ID_COLS, TARGET

FEATURES_DEFAULT = Path("data/processed/features.parquet")
LABELS_DEFAULT = Path("data/processed/claim_labels.parquet")
REPORT_FILES = [
    "metrics_table.csv",
    "topk_table.csv",
    "calibration_table.csv",
    "metrics_by_claim_type.csv",
    "metrics_by_month.csv",
    "shap_importance.csv",
    "feature_importance_gain.csv",
    "example_explanations.csv",
    "run_log.csv",
    "model_report.md",
    "rag_eval.md",
]
REPORT_DIRS = ["figures", "root_cause"]


def sample_by_month(df: pd.DataFrame, total: int, seed: int) -> pd.DataFrame:
    """Equal-sized sample per month; weight = real claims each sampled claim stands for."""
    month = pd.to_datetime(df["from_dt"]).dt.to_period("M").astype(str)
    per_month = max(1, total // month.nunique())
    parts = []
    for _, g in df.groupby(month):
        take = min(len(g), per_month)
        part = g.sample(take, random_state=seed).copy()
        part["weight"] = len(g) / take
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


def build(
    features_path: Path,
    labels_path: Path,
    models_dir: Path,
    reports_dir: Path,
    out_dir: Path,
    total: int = 60_000,
    seed: int = 42,
) -> dict:
    cols = ID_COLS + FEATURES + [TARGET]
    df = pd.read_parquet(features_path, columns=cols)
    sample = sample_by_month(df, total, seed)
    if labels_path.exists():
        labels = pq.read_table(labels_path, columns=["claim_id", "carc_code"]).to_pandas()
        sample = sample.merge(labels, on="claim_id", how="left")
    else:
        sample["carc_code"] = None
    bundle = load_bundle(models_dir)
    sample["p_model"] = predict_proba(bundle, to_frame(sample.to_dict("records"), bundle))
    sample = sample.drop(columns=["bene_id"])  # not needed by the app
    sample["from_dt"] = pd.to_datetime(sample["from_dt"]).dt.date

    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "model").mkdir(parents=True)
    sample.to_parquet(out_dir / "claims_sample.parquet", index=False, compression="snappy")
    for name in ("lgbm_denial.txt", "feature_spec.json"):
        shutil.copy(models_dir / name, out_dir / "model" / name)
    for name in REPORT_FILES:
        if (reports_dir / name).exists():
            (out_dir / "reports").mkdir(exist_ok=True)
            shutil.copy(reports_dir / name, out_dir / "reports" / name)
    for sub in REPORT_DIRS:
        src = reports_dir / sub
        if src.exists():
            shutil.copytree(src, out_dir / "reports" / sub, dirs_exist_ok=True)
    manifest = {
        "created": date.today().isoformat(),
        "sample_rows": int(len(sample)),
        "source_rows": int(len(df)),
        "model_version": bundle.version,
        "note": "Evenly sampled by month; use the weight column to scale up. Labels are simulated.",
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", type=Path, default=FEATURES_DEFAULT)
    ap.add_argument("--labels", type=Path, default=LABELS_DEFAULT)
    ap.add_argument("--models", type=Path, default=Path("models"))
    ap.add_argument("--reports", type=Path, default=Path("reports"))
    ap.add_argument("--out", type=Path, default=Path("demo"))
    ap.add_argument("--rows", type=int, default=60_000)
    args = ap.parse_args()
    manifest = build(args.features, args.labels, args.models, args.reports, args.out, args.rows)
    size = sum(f.stat().st_size for f in args.out.rglob("*") if f.is_file()) / 1e6
    print(json.dumps(manifest, indent=2))
    print(f"demo folder: {size:.1f} MB")


if __name__ == "__main__":
    main()
