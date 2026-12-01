"""Request and response models for the API (validated by Pydantic)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ClaimFeatures(BaseModel):
    """The model's inputs. Field names match the dbt feature table."""

    model_config = ConfigDict(extra="forbid")

    claim_type: Literal["inpatient", "outpatient", "carrier"]
    amount: float = Field(ge=0, description="Claim value in dollars")
    amount_log: float | None = Field(None, description="Natural log of amount; computed if omitted")
    n_lines: int = Field(1, ge=1, le=100)
    procedure_unknown: int = Field(0, ge=0, le=1)
    dx_group: str | None = None
    drg_code: str | None = None
    los_days: float | None = Field(None, ge=0)
    claim_month: int = Field(ge=1, le=12)
    age_at_claim: float | None = Field(None, ge=0, le=120)
    sex: str | None = None
    coverage_active: int = Field(1, ge=0, le=1)
    chronic_count_prior_year: float | None = Field(None, ge=0)
    member_claims_prior_90d: int = Field(0, ge=0)
    days_to_file: int = Field(ge=0, le=1500)
    auth_required: int = Field(0, ge=0, le=1)
    auth_on_file: int = Field(1, ge=0, le=1)
    provider_prior_claims: int = Field(0, ge=0)
    provider_prior_denied: int = Field(0, ge=0)
    provider_claims_prior_30d: int = Field(0, ge=0)
    provider_denial_rate_smoothed: float = Field(0.10, ge=0, le=1)


class Driver(BaseModel):
    feature: str
    value: str | None
    shap: float


class PredictRequest(BaseModel):
    claim_id: str | None = None
    features: ClaimFeatures
    explain: bool = False
    top_k: int = Field(5, ge=1, le=15)


class PredictResponse(BaseModel):
    claim_id: str | None
    probability: float
    risk_band: Literal["low", "medium", "high"]
    expected_loss: float
    model_version: str
    drivers: list[Driver] | None = None


class WhatIfRequest(BaseModel):
    claim_id: str | None = None
    features: ClaimFeatures


class Scenario(BaseModel):
    fix: str
    label: str
    changes: dict
    probability: float
    change_in_probability: float
    risk_band: Literal["low", "medium", "high"]


class WhatIfResponse(BaseModel):
    claim_id: str | None
    baseline_probability: float
    model_version: str
    scenarios: list[Scenario]


class RankItem(BaseModel):
    claim_id: str
    features: ClaimFeatures


class RankRequest(BaseModel):
    claims: list[RankItem] = Field(min_length=1, max_length=5000)
    review_share: float = Field(0.10, gt=0, le=1)


class RankedClaim(BaseModel):
    rank: int
    claim_id: str
    probability: float
    expected_loss: float
    risk_band: Literal["low", "medium", "high"]
    in_review_queue: bool


class RankResponse(BaseModel):
    model_version: str
    claims_scored: int
    claims_to_review: int
    expected_loss_in_queue_share: float
    items: list[RankedClaim]


class HealthResponse(BaseModel):
    status: Literal["ok", "model_not_loaded"]
    model_version: str | None
    features: int | None
