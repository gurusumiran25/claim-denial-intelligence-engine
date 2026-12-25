"""FastAPI service for claim denial scoring.

Run locally:
    uvicorn src.serving.api:app --port 8000
Docs are served at http://localhost:8000/docs. The model folder is taken from the MODELS_DIR
environment variable, then ./models, then ./demo/model.
"""

from __future__ import annotations

import math
import time
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
from fastapi import FastAPI, HTTPException, Request

from src.serving.model_store import (
    ModelBundle,
    load_bundle,
    predict_proba,
    risk_band,
    to_frame,
    top_drivers,
)
from src.serving.schemas import (
    HealthResponse,
    PredictRequest,
    PredictResponse,
    RankedClaim,
    RankRequest,
    RankResponse,
    WhatIfRequest,
    WhatIfResponse,
)
from src.serving.whatif import what_if


def _record(features) -> dict:
    rec = features.model_dump()
    if rec.get("amount_log") is None:
        rec["amount_log"] = math.log(max(rec["amount"], 1e-6))
    return rec


def create_app(models_dir: Path | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            app.state.bundle = load_bundle(models_dir)
        except FileNotFoundError:
            app.state.bundle = None
        yield

    app = FastAPI(
        title="Claim Denial Intelligence Engine API",
        version="1.0.0",
        description=(
            "Scores healthcare claims for denial risk before submission. Labels are simulated "
            "(see the model card), so scores demonstrate the method, not a real payer."
        ),
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def timing(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        response.headers["X-Process-Time-ms"] = f"{(time.perf_counter() - start) * 1000:.1f}"
        return response

    def bundle_of(request: Request) -> ModelBundle:
        bundle = request.app.state.bundle
        if bundle is None:
            raise HTTPException(status_code=503, detail="model not loaded")
        return bundle

    @app.get("/health", response_model=HealthResponse)
    def health(request: Request) -> HealthResponse:
        bundle = request.app.state.bundle
        if bundle is None:
            return HealthResponse(status="model_not_loaded", model_version=None, features=None)
        return HealthResponse(
            status="ok", model_version=bundle.version, features=len(bundle.features)
        )

    @app.get("/ready")
    def readiness(request: Request) -> dict:
        """Return success only when the model bundle is loaded and serving."""
        bundle = request.app.state.bundle
        if bundle is None:
            raise HTTPException(status_code=503, detail="model not loaded")
        return {"status": "ready", "model_version": bundle.version}

    @app.get("/model")
    def model_info(request: Request) -> dict:
        bundle = bundle_of(request)
        return {
            "model_version": bundle.version,
            "features": bundle.features,
            "training_denial_rate": bundle.base_rate,
            "risk_bands": {"high": ">= 3x training rate", "medium": ">= 1.2x training rate"},
            "note": "Labels are simulated; see docs/model_card.md.",
        }

    @app.post("/predict", response_model=PredictResponse)
    def predict(req: PredictRequest, request: Request) -> PredictResponse:
        bundle = bundle_of(request)
        X = to_frame([_record(req.features)], bundle)
        p = float(predict_proba(bundle, X)[0])
        drivers = top_drivers(bundle, X, req.top_k)[0] if req.explain else None
        return PredictResponse(
            claim_id=req.claim_id,
            probability=p,
            risk_band=risk_band(p, bundle.base_rate),
            expected_loss=p * req.features.amount,
            model_version=bundle.version,
            drivers=drivers,
        )

    @app.post("/whatif", response_model=WhatIfResponse)
    def whatif(req: WhatIfRequest, request: Request) -> WhatIfResponse:
        bundle = bundle_of(request)
        result = what_if(bundle, _record(req.features))
        return WhatIfResponse(
            claim_id=req.claim_id,
            baseline_probability=result["baseline_probability"],
            model_version=bundle.version,
            scenarios=result["scenarios"],
        )

    @app.post("/rank", response_model=RankResponse)
    def rank(req: RankRequest, request: Request) -> RankResponse:
        bundle = bundle_of(request)
        ids = [c.claim_id for c in req.claims]
        if len(set(ids)) != len(ids):
            raise HTTPException(status_code=422, detail="claim_id values must be unique")
        X = to_frame([_record(c.features) for c in req.claims], bundle)
        p = predict_proba(bundle, X)
        amount = np.array([c.features.amount for c in req.claims])
        loss = p * amount
        order = np.argsort(-loss, kind="stable")
        n_review = max(1, math.ceil(req.review_share * len(ids)))
        total_loss = float(loss.sum())
        queue_loss = float(loss[order[:n_review]].sum())
        items = [
            RankedClaim(
                rank=r + 1,
                claim_id=ids[i],
                probability=float(p[i]),
                expected_loss=float(loss[i]),
                risk_band=risk_band(float(p[i]), bundle.base_rate),
                in_review_queue=r < n_review,
            )
            for r, i in enumerate(order)
        ]
        return RankResponse(
            model_version=bundle.version,
            claims_scored=len(ids),
            claims_to_review=n_review,
            expected_loss_in_queue_share=queue_loss / total_loss if total_loss > 0 else 0.0,
            items=items,
        )

    return app


app = create_app()
