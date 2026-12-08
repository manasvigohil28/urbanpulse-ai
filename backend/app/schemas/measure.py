# =============================================
# SCHEMAS: measure.py
# Sustainability Engine schemas.
# Tracks CO₂, NOₓ, PM2.5, fuel savings, and attribution.
# =============================================

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class SustainabilityMetrics(BaseModel):
    """High-level sustainability KPIs for today."""
    co2_today_tonnes:    float
    co2_target_tonnes:   float
    co2_avoided_tonnes:  float
    nox_level:           str           # Good | Moderate | Poor | Hazardous
    pm25_ugm3:           float         # μg/m³
    pm25_grade:          str
    trees_equivalent:    int           # CO₂ avoided ≈ N trees for one year
    weekly_reduction_pct: float


class EmissionDataPoint(BaseModel):
    """Hourly emission data point."""
    hour:    str
    co2:     float   # tonnes
    nox:     float   # tonnes
    pm25:    float   # μg/m³
    avoided: float   # tonnes CO₂ avoided this hour
    current: bool    = False


class WeeklyEmissionPoint(BaseModel):
    """Daily emission data for weekly trend chart."""
    day:     str
    co2:     float
    avoided: float


class EmissionAttribution(BaseModel):
    """How much CO₂ was saved by each AI action type."""
    action: str
    saved:  float    # tonnes


class MeasureResponse(BaseModel):
    """Full measure page payload."""
    metrics:          SustainabilityMetrics
    hourly_data:      List[EmissionDataPoint]
    weekly_data:      List[WeeklyEmissionPoint]
    attribution:      List[EmissionAttribution]
    compliance_status: str = "COMPLIANT"   # COMPLIANT | AT_RISK | NON_COMPLIANT
