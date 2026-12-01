"""What-if scenarios: re-score a claim with one fix applied, to show which fix lowers the risk most.

These are model estimates under the simulated denial rules, not guarantees of what a payer would do.
"""

from __future__ import annotations

from src.serving.model_store import ModelBundle, predict_proba, risk_band, to_frame

FIXES = {
    "obtain_authorization": {
        "label": "Obtain the required authorization before submitting",
        "applies": lambda f: f.get("auth_required") == 1 and f.get("auth_on_file") == 0,
        "change": {"auth_on_file": 1},
    },
    "submit_within_30_days": {
        "label": "Submit within 30 days of the service",
        "applies": lambda f: f.get("days_to_file", 0) > 30,
        "change": {"days_to_file": 30},
    },
    "add_procedure_code": {
        "label": "Add the missing procedure code",
        "applies": lambda f: f.get("procedure_unknown") == 1,
        "change": {"procedure_unknown": 0},
    },
    "verify_coverage": {
        "label": "Confirm active coverage before billing",
        "applies": lambda f: f.get("coverage_active") == 0,
        "change": {"coverage_active": 1},
    },
    "split_long_claim": {
        "label": "Split the claim so it has at most 5 service lines",
        "applies": lambda f: f.get("n_lines", 1) >= 6,
        "change": {"n_lines": 5},
    },
}


def what_if(bundle: ModelBundle, features: dict) -> dict:
    """Baseline probability plus one scenario per applicable fix and one with all fixes."""
    applicable = {k: v for k, v in FIXES.items() if v["applies"](features)}
    scenarios = [("baseline", {})]
    scenarios += [(k, v["change"]) for k, v in applicable.items()]
    combined: dict = {}
    for v in applicable.values():
        combined.update(v["change"])
    if len(applicable) > 1:
        scenarios.append(("all_applicable_fixes", combined))
    records = [{**features, **change} for _, change in scenarios]
    probs = predict_proba(bundle, to_frame(records, bundle))
    baseline = float(probs[0])
    out = []
    for (name, change), p in zip(scenarios[1:], probs[1:], strict=True):
        out.append(
            {
                "fix": name,
                "label": applicable[name]["label"]
                if name in applicable
                else "Apply every fix above",
                "changes": change,
                "probability": float(p),
                "change_in_probability": float(p) - baseline,
                "risk_band": risk_band(float(p), bundle.base_rate),
            }
        )
    out.sort(key=lambda s: s["change_in_probability"])
    return {"baseline_probability": baseline, "scenarios": out}
