# =============================================
# SCHEMAS: optimize.py
# Optimization Engine result contracts.
# OptimizationResult defines what the signal optimizer must return.
# =============================================

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.schemas.common import AIDecisionTrace


class SignalPhase(BaseModel):
    """A single phase in a signal cycle plan."""
    direction:  str         # "northbound" | "southbound" | "eastbound" | "westbound"
    green_s:    int         # green duration seconds
    yellow_s:   int = 3
    red_s:      int         # computed from other phases


class OptimizationResult(BaseModel):
    """
    ── AI ENGINE CONTRACT ──
    Optimization Engine output (future: reinforcement learning / Webster's method).
    Current: placeholder signal plan with estimated savings.
    Phase 3: RL agent produces signal_plan tuned to real-time flow.

    Sub-responsibilities:
      · Signal Plan Generation       → signal_plan (phase timings)
      · Delay Reduction Estimation   → delay_reduction_percent
      · Fuel/CO₂ Savings Calculation → fuel_saved_liters, co2_saved_kg
    """
    intersection_id:          str
    intersection_name:        str
    zone:                     str
    control_mode:             str              # ai | manual | adaptive
    current_cycle_s:          int              # current signal cycle in seconds
    optimized_cycle_s:        int
    signal_plan:              List[SignalPhase]
    delay_reduction_percent:  float
    throughput_gain_percent:  float
    fuel_saved_liters:        float
    co2_saved_kg:             float
    vehicles_per_hour:        int
    confidence:               float = Field(..., ge=0.0, le=1.0)
    status:                   str   # pending | applied | rejected | expired
    decision_trace:           AIDecisionTrace


class OptimizeResponse(BaseModel):
    """Full optimize page payload."""
    recommendations:       List[OptimizationResult]
    total_delay_reduction: float
    total_co2_saved_kg:    float
    signals_optimized:     int
    signals_manual:        int
    network_efficiency:    float   = Field(..., ge=0.0, le=1.0)
