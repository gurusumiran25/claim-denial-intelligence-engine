"""Measure API latency in-process (no network): single predictions and batch ranking.

Run: python -m src.serving.benchmark
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from src.serving.api import create_app

EXAMPLE = {
    "claim_type": "outpatient",
    "amount": 250.0,
    "n_lines": 2,
    "claim_month": 5,
    "age_at_claim": 74.0,
    "sex": "1",
    "days_to_file": 20,
    "auth_required": 0,
    "auth_on_file": 1,
    "provider_denial_rate_smoothed": 0.1,
}


def timed(fn, repeats: int) -> list[float]:
    out = []
    for _ in range(repeats):
        t = time.perf_counter()
        fn()
        out.append((time.perf_counter() - t) * 1000)
    return out


def run(models_dir: Path | None, out: Path | None) -> str:
    rng = np.random.default_rng(0)
    with TestClient(create_app(models_dir)) as client:
        client.post("/predict", json={"features": EXAMPLE})  # warm up
        rows = [
            (
                "POST /predict (1 claim)",
                timed(lambda: client.post("/predict", json={"features": EXAMPLE}), 200),
            )
        ]
        rows.append(
            (
                "POST /predict with explanation",
                timed(
                    lambda: client.post("/predict", json={"features": EXAMPLE, "explain": True}),
                    100,
                ),
            )
        )
        for n in (1000, 5000):
            claims = [
                {
                    "claim_id": f"B{i}",
                    "features": {
                        **EXAMPLE,
                        "amount": float(rng.integers(20, 5000)),
                        "days_to_file": int(rng.integers(1, 300)),
                    },
                }
                for i in range(n)
            ]
            rows.append(
                (
                    f"POST /rank ({n} claims)",
                    timed(lambda c=claims: client.post("/rank", json={"claims": c}), 5),
                )
            )
    lines = [
        "# API latency (in-process, this machine)",
        "",
        "| Request | median ms | p95 ms |",
        "|---|---|---|",
    ]
    for name, ms in rows:
        lines.append(f"| {name} | {np.median(ms):.1f} | {np.percentile(ms, 95):.1f} |")
    text = "\n".join(lines) + "\n"
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text)
    return text


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=Path("reports/api_benchmark.md"))
    args = ap.parse_args()
    print(run(args.models, args.out))


if __name__ == "__main__":
    main()
