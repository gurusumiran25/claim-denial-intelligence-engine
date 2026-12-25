import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.serving.api import create_app
from src.serving.model_store import load_bundle, predict_proba, risk_band, to_frame, top_drivers
from src.serving.whatif import FIXES, what_if
from src.training.train import run
from tests.test_training import make_features


@pytest.fixture(scope="module")
def models_dir(tmp_path_factory):
    root = tmp_path_factory.mktemp("serve")
    make_features(24000).to_parquet(root / "features.parquet", index=False)
    run(
        root / "features.parquet",
        root / "reports",
        root / "models",
        labels_path=root / "none.parquet",
        lr_rows=6000,
        n_estimators=80,
        shap_rows=300,
        drop=("dx_group", "drg_code"),
    )
    return root / "models"


@pytest.fixture(scope="module")
def client(models_dir):
    with TestClient(create_app(models_dir)) as c:
        yield c


def claim(**kw):
    base = {
        "claim_type": "outpatient",
        "amount": 250.0,
        "n_lines": 2,
        "procedure_unknown": 0,
        "claim_month": 5,
        "age_at_claim": 74.0,
        "sex": "1",
        "coverage_active": 1,
        "chronic_count_prior_year": 2,
        "member_claims_prior_90d": 3,
        "days_to_file": 20,
        "auth_required": 0,
        "auth_on_file": 1,
        "provider_prior_claims": 120,
        "provider_prior_denied": 12,
        "provider_claims_prior_30d": 30,
        "provider_denial_rate_smoothed": 0.10,
    }
    return {**base, **kw}


def test_bundle_loads_and_scores(models_dir):
    bundle = load_bundle(models_dir)
    assert bundle.version.startswith("lgbm-") and len(bundle.features) == 19
    X = to_frame([claim(), claim(days_to_file=200)], bundle)
    p = predict_proba(bundle, X)
    assert p.shape == (2,) and ((p > 0) & (p < 1)).all()
    assert p[1] > p[0]  # filing very late must raise the risk


def test_risk_band_uses_multiples_of_the_training_rate():
    assert risk_band(0.40, 0.10) == "high" and risk_band(0.15, 0.10) == "medium"
    assert risk_band(0.05, 0.10) == "low"


def test_drivers_name_the_main_feature(models_dir):
    bundle = load_bundle(models_dir)
    X = to_frame([claim(days_to_file=300)], bundle)
    drivers = top_drivers(bundle, X, 3)[0]
    assert len(drivers) == 3 and drivers[0]["feature"] == "days_to_file" and drivers[0]["shap"] > 0


def test_what_if_only_offers_applicable_fixes(models_dir):
    bundle = load_bundle(models_dir)
    res = what_if(bundle, claim(auth_required=1, auth_on_file=0, days_to_file=120))
    names = {s["fix"] for s in res["scenarios"]}
    assert {"obtain_authorization", "submit_within_30_days", "all_applicable_fixes"} <= names
    assert "verify_coverage" not in names
    assert all(s["change_in_probability"] <= 1e-9 for s in res["scenarios"])
    assert res["scenarios"][0]["change_in_probability"] < 0
    none = what_if(bundle, claim())
    assert none["scenarios"] == [] and set(FIXES) >= {"obtain_authorization"}


def test_health_and_model_endpoints(client):
    h = client.get("/health").json()
    assert h["status"] == "ok" and h["features"] == 19
    m = client.get("/model").json()
    assert m["model_version"] == h["model_version"] and len(m["features"]) == 19


def test_readiness_requires_loaded_model(client, tmp_path):
    assert client.get("/ready").status_code == 200
    with TestClient(create_app(tmp_path / "missing-model")) as c:
        assert c.get("/ready").status_code == 503


def test_predict_endpoint(client):
    r = client.post(
        "/predict", json={"claim_id": "A1", "features": claim(days_to_file=250), "explain": True}
    )
    assert r.status_code == 200
    body = r.json()
    assert 0 < body["probability"] < 1 and body["risk_band"] in {"low", "medium", "high"}
    assert body["expected_loss"] == pytest.approx(body["probability"] * 250.0)
    assert body["drivers"] and "X-Process-Time-ms" in r.headers


def test_predict_rejects_bad_input(client):
    assert client.post("/predict", json={"features": claim(claim_type="dental")}).status_code == 422
    assert client.post("/predict", json={"features": claim(amount=-5)}).status_code == 422
    assert (
        client.post("/predict", json={"features": {**claim(), "typo_field": 1}}).status_code == 422
    )


def test_whatif_endpoint(client):
    r = client.post(
        "/whatif", json={"claim_id": "W1", "features": claim(auth_required=1, auth_on_file=0)}
    )
    assert r.status_code == 200 and r.json()["scenarios"][0]["fix"] == "obtain_authorization"


def test_rank_endpoint(client):
    rng = np.random.default_rng(0)
    claims = [
        {
            "claim_id": f"R{i}",
            "features": claim(
                amount=float(rng.integers(50, 5000)), days_to_file=int(rng.integers(1, 250))
            ),
        }
        for i in range(200)
    ]
    r = client.post("/rank", json={"claims": claims, "review_share": 0.1})
    assert r.status_code == 200
    body = r.json()
    assert body["claims_scored"] == 200 and body["claims_to_review"] == 20
    losses = [i["expected_loss"] for i in body["items"]]
    assert losses == sorted(losses, reverse=True)
    assert sum(i["in_review_queue"] for i in body["items"]) == 20
    assert body["expected_loss_in_queue_share"] > 0.1  # the queue beats random review
    dup = client.post("/rank", json={"claims": [claims[0], claims[0]]})
    assert dup.status_code == 422


def test_service_reports_missing_model(tmp_path):
    with TestClient(create_app(tmp_path / "nothing")) as c:
        assert c.get("/health").json()["status"] == "model_not_loaded"
        assert c.post("/predict", json={"features": claim()}).status_code == 503


def test_demo_bundle_is_built_and_scored(models_dir, tmp_path):
    from src.serving import make_demo_bundle as mdb

    feats = make_features(12000)
    feats["bene_id"] = "B1"
    path = tmp_path / "features.parquet"
    feats.to_parquet(path, index=False)
    labels = pd.DataFrame({"claim_id": feats["claim_id"], "carc_code": "CO-29"})
    labels.to_parquet(tmp_path / "labels.parquet", index=False)
    reports = tmp_path / "reports"
    reports.mkdir()
    (reports / "metrics_table.csv").write_text("model,split\nx,test\n")
    out = tmp_path / "demo"
    manifest = mdb.build(path, tmp_path / "labels.parquet", models_dir, reports, out, total=3000)
    assert manifest["sample_rows"] <= 3000 and (out / "model" / "lgbm_denial.txt").exists()
    sample = pd.read_parquet(out / "claims_sample.parquet")
    assert {"p_model", "weight", "carc_code", "is_denied"} <= set(sample.columns)
    assert "bene_id" not in sample.columns
    # weights rebuild the true monthly volume
    months = pd.to_datetime(sample["from_dt"]).dt.to_period("M").astype(str)
    est = sample.groupby(months)["weight"].sum().sum()
    assert est == pytest.approx(len(feats), rel=0.01)
    assert (out / "reports" / "metrics_table.csv").exists()
