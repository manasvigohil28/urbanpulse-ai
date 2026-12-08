# =============================================
# SCHEMAS: common.py
# Shared response envelopes and AI contract primitives.
# Every API response uses APIResponse[T] — never raw dicts.
# =============================================

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field

DataT = TypeVar("DataT")


# ── AI Decision Trace ─────────────────────────────────────────────────────────

class ExpectedImpact(BaseModel):
    """
    Quantified impact of a recommendation.
    Populated by optimization/prediction engines.
    Future: derived from simulation runs.
    """
    delay_reduction:       Optional[str] = None    # e.g. "-21%"
    co2_saved:             Optional[str] = None    # e.g. "-14%"
    throughput_gain:       Optional[str] = None    # e.g. "+8%"
    vehicles_affected:     Optional[int] = None
    resolution_eta_minutes: Optional[int] = None
    fuel_saved_liters:     Optional[float] = None


class AIDecisionTrace(BaseModel):
    """
    Explainable AI object attached to every recommendation.

    Design intent: judges and operators can see WHY the AI made a decision.
    No LLM required — pure rule-based transparency.
    Future: ML models populate reasoning[] with feature attributions.
    """
    # Allow fields prefixed with 'model_' without Pydantic namespace warnings
    model_config = ConfigDict(protected_namespaces=())

    recommendation:  str
    confidence:      float = Field(..., ge=0.0, le=1.0, description="0.0–1.0")
    reasoning:       List[str] = Field(..., description="Human-readable reasoning bullets")
    expected_impact: ExpectedImpact = Field(default_factory=ExpectedImpact)
    model_version:   str = "rules-v1"    # bump when real ML replaces placeholder


# ── Standard API Envelope ─────────────────────────────────────────────────────

class APIResponse(BaseModel, Generic[DataT]):
    """
    Universal response wrapper.
    Every endpoint returns this — the frontend can always trust the shape.

    {
        "success": true,
        "timestamp": "2026-07-17T06:30:00Z",
        "data": { ... },
        "message": ""
    }
    """
    success:   bool          = True
    timestamp: str           = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    data:      DataT
    message:   str           = ""

    class Config:
        arbitrary_types_allowed = True


class ErrorResponse(BaseModel):
    """
    Standard error envelope. Returned on 4xx and 5xx.

    {
        "success": false,
        "timestamp": "...",
        "error": "Not Found",
        "code": 404,
        "detail": "Camera cam-999 does not exist"
    }
    """
    success:   bool = False
    timestamp: str  = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    error:     str
    code:      int
    detail:    Optional[str] = None
