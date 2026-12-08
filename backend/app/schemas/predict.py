# =============================================
# SCHEMAS: predict.py
# Prediction Engine result contracts.
# PredictionResult defines exactly what the ML model must return.
# =============================================

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field

from app.schemas.common import AIDecisionTrace


class PredictionResult(BaseModel):
    """
    ── AI ENGINE CONTRACT ──
    Prediction Engine output contract (future: LSTM / XGBoost model).
    Current: populated with mock forecast data.
    Phase 3: ML model inference populates these fields exactly.

    Sub-responsibilities:
      · Congestion Risk Scoring   → congestion_risk, predicted_los
      · ETA Estimation            → eta_change_minutes
      · Event Impact Forecasting  → surge_percent, los_change
      · LOS Prediction            → current_los → predicted_los
    """
    id:                     str
    zone:                   str
    current_los:            str = Field(..., pattern="^[A-F]$")
    predicted_los:          str = Field(..., pattern="^[A-F]$")
    horizon_minutes:        int                                  # 15 | 30 | 60
    congestion_risk:        float = Field(..., ge=0.0, le=1.0)  # 0=clear, 1=gridlock
    eta_change_minutes:     float                               # positive = worse
    confidence:             float = Field(..., ge=0.0, le=1.0)
    severity:               str                                  # critical | high | medium | low
    affected_intersections: List[str]
    lat:                    Optional[float] = None
    lng:                    Optional[float] = None
    decision_trace:         AIDecisionTrace


class TrafficVolumePoint(BaseModel):
    """Hourly traffic volume data point (today vs baseline)."""
    time:     str
    vehicles: int
    baseline: int
    current:  bool = False


class Intersection(BaseModel):
    """A ranked congested intersection."""
    rank:  int
    name:  str
    zone:  str
    los:   str = Field(..., pattern="^[A-F]$")
    delay: str           # "18.4 min"
    ai:    bool          # AI-controlled signal
    lat:   Optional[float] = None
    lng:   Optional[float] = None


class LOSBucket(BaseModel):
    """LOS distribution bucket for donut chart."""
    grade:      str = Field(..., pattern="^[A-F]$")
    label:      str
    count:      int
    color:      str
    percentage: float


class EventImpact(BaseModel):
    """Predicted impact of a future event (e.g. cricket match)."""
    event_id:       str
    impact:         str
    surge_percent:  float
    los_change:     str
    recommendation: str
    decision_trace: AIDecisionTrace


class PredictResponse(BaseModel):
    """Full predict page payload."""
    predictions:     List[PredictionResult]
    traffic_volume:  List[TrafficVolumePoint]
    intersections:   List[Intersection]
    los_distribution: List[LOSBucket]
