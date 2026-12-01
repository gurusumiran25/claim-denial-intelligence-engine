"""Load the trained LightGBM model and score claims. Used by the API and the Streamlit app.

The model files (`lgbm_denial.txt`, `feature_spec.json`) are written by
`python -m src.training.train`. Probabilities are the raw LightGBM outputs (Platt scaling gave
no benefit, ADR-013).
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from src.training.features import encode

HIGH_MULTIPLE = 3.0  # risk band "high": at least 3x the training denial rate
MEDIUM_MULTIPLE = 1.2  # risk band "medium": at least 1.2x the training denial rate


@dataclass
class ModelBundle:
    booster: lgb.Booster
    spec: dict
    version: str

    @property
    def features(self) -> list[str]:
        return list(self.spec["features"])

    @property
    def base_rate(self) -> float:
        return float(self.spec["base_rate"])


def default_models_dir() -> Path:
    env = os.getenv("MODELS_DIR")
    if env:
        return Path(env)
    for candidate in (Path("models"), Path("demo/model")):
        if (candidate / "lgbm_denial.txt").exists():
            return candidate
    return Path("models")


def load_bundle(models_dir: Path | None = None) -> ModelBundle:
    models_dir = Path(models_dir) if models_dir else default_models_dir()
    model_file = models_dir / "lgbm_denial.txt"
    spec_file = models_dir / "feature_spec.json"
    if not model_file.exists() or not spec_file.exists():
        raise FileNotFoundError(
            f"no trained model in {models_dir} (run python -m src.training.train)"
        )
    digest = hashlib.sha256(model_file.read_bytes()).hexdigest()[:8]
    return ModelBundle(
        booster=lgb.Booster(model_file=str(model_file)),
        spec=json.loads(spec_file.read_text()),
        version=f"lgbm-{digest}",
    )


def to_frame(records: list[dict], bundle: ModelBundle) -> pd.DataFrame:
    """Turn claim dictionaries into the exact frame the model expects."""
    raw = pd.DataFrame(records)
    if "amount_log" not in raw and "amount" in raw:
        raw["amount_log"] = np.log(raw["amount"].clip(lower=1e-6))
    return encode(raw, bundle.spec["categories"], bundle.features)


def predict_proba(bundle: ModelBundle, X: pd.DataFrame) -> np.ndarray:
    return np.asarray(bundle.booster.predict(X[bundle.features]), dtype="float64")


def risk_band(p: float, base_rate: float) -> str:
    if p >= HIGH_MULTIPLE * base_rate:
        return "high"
    if p >= MEDIUM_MULTIPLE * base_rate:
        return "medium"
    return "low"


def top_drivers(bundle: ModelBundle, X: pd.DataFrame, k: int = 5) -> list[list[dict]]:
    """TreeSHAP drivers (log-odds) for each row: the k features that move the score most."""
    X = X[bundle.features]
    contrib = bundle.booster.predict(X, pred_contrib=True)[:, :-1]
    names = list(X.columns)
    out = []
    for i in range(len(X)):
        order = np.argsort(-np.abs(contrib[i]))[:k]
        out.append(
            [
                {
                    "feature": names[j],
                    "value": None if pd.isna(X.iloc[i, j]) else str(X.iloc[i, j]),
                    "shap": float(contrib[i, j]),
                }
                for j in order
            ]
        )
    return out
