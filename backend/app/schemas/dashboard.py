# =============================================
# SCHEMAS: dashboard.py
# Dashboard / Mission Control response models.
# DashboardState is the full city snapshot returned by get_dashboard_state().
# =============================================

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field

from app.schemas.common import AIDecisionTrace


class CityHealth(BaseModel):
    """Overall health score of the city traffic network."""
    score:  int    = Field(..., ge=0, le=100)
    label:  str                               # EXCELLENT | GOOD | FAIR | POOR | CRITICAL
    trend:  str                               # e.g. "+3 from yesterday"
    color:  str                               # emerald | yellow | red


class SystemStatus(BaseModel):
    """Hardware and AI coverage across the city."""
    intersections:  dict    # { total, active, offline }
    cameras:        dict    # { total, online, offline }
    signals:        dict    # { total, aiControlled, manual }
    ai_confidence:  float   = Field(..., ge=0.0, le=100.0)
    data_freshness: str
    shift:          str
    operator:       str
    city:           str


class Sparkline(BaseModel):
    """Time-series mini-chart data."""
    values: List[float]


class KPIMetric(BaseModel):
    """A single KPI card for the dashboard grid."""
    id:          str
    label:       str
    value:       str
    unit:        str    = ""
    delta:       float
    delta_label: str
    trend:       str    = Field(..., pattern="^(up|down|stable)$")
    positive:    bool   # True if the trend direction is good
    color:       str
    sparkline:   List[float]


class Alert(BaseModel):
    """An active operational alert with AI decision trace."""
    id:               str
    severity:         str
    type:             str
    title:            str
    description:      str
    location:         str
    zone:             str
    timestamp:        str
    confidence:       int = Field(..., ge=0, le=100)
    ai_recommendation: str
    status:           str
    decision_trace:   Optional[AIDecisionTrace] = None


class RecentEvent(BaseModel):
    """An event in the operational timeline."""
    id:        str
    type:      str
    title:     str
    detail:    str
    timestamp: str
    icon:      str
    color:     str


class SignalRecommendation(BaseModel):
    """An AI-generated signal timing recommendation."""
    id:           str
    intersection: str
    action:       str
    impact:       str
    time_saved:   str
    status:       str
    confidence:   int = Field(..., ge=0, le=100)
    decision_trace: Optional[AIDecisionTrace] = None


class DashboardState(BaseModel):
    """
    Full city operational snapshot.
    Returned by DashboardEngine.get_dashboard_state().
    One object → one API response → one frontend render.
    """
    city_health:            CityHealth
    system_status:          SystemStatus
    kpis:                   List[KPIMetric]
    alerts:                 List[Alert]
    recent_events:          List[RecentEvent]
    signal_recommendations: List[SignalRecommendation]
    generated_at:           str
    mission_status:         str = "NOMINAL"  # NOMINAL | ELEVATED | CRITICAL
