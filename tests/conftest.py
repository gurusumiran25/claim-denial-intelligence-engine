"""Shared fixtures: a small trained model and a complete demo folder built from synthetic data."""

import numpy as np
import pandas as pd
import pytest

from src.analysis import root_cause as rc
from src.serving import make_demo_bundle as mdb
from src.training.train import run
from tests.test_training import make_features

REASONS = ["CO-29", "CO-197", "CO-16", "CO-50", "CO-4", "CO-97", "CO-27", "CO-11"]


@pytest.fixture(scope="session")
def demo_dir(tmp_path_factory):
    root = tmp_path_factory.mktemp("demo_build")
    rng = np.random.default_rng(11)
    feats = make_features(24000)
    feats["bene_id"] = "B1"
    feats["provider_id"] = [f"T:{i % 60}" for i in range(len(feats))]
    feats.to_parquet(root / "features.parquet", index=False)
    denied = feats["is_denied"].to_numpy() == 1
    codes = np.where(denied, rng.choice(REASONS, len(feats)), None)
    labels = pd.DataFrame(
        {
            "claim_id": feats["claim_id"],
            "is_denied": feats["is_denied"],
            "carc_code": codes,
            "days_to_file": feats["days_to_file"],
            "auth_required": feats["auth_required"].astype(bool),
            "auth_on_file": feats["auth_on_file"].astype(bool),
        }
    )
    labels.to_parquet(root / "labels.parquet", index=False)
    claims = feats[["claim_id", "claim_type", "provider_id", "from_dt", "amount"]].copy()
    claims["from_dt"] = pd.to_datetime(claims["from_dt"])
    claims.to_parquet(root / "claims.parquet", index=False)
    run(
        root / "features.parquet",
        root / "reports",
        root / "models",
        labels_path=root / "none.parquet",
        lr_rows=6000,
        n_estimators=60,
        shap_rows=300,
        drop=("dx_group", "drg_code"),
    )
    rc.run(root / "claims.parquet", root / "labels.parquet", root / "reports" / "root_cause")
    mdb.build(
        root / "features.parquet",
        root / "labels.parquet",
        root / "models",
        root / "reports",
        root / "demo",
        total=6000,
    )
    return root / "demo"
