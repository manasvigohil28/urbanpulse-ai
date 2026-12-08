# =============================================
# SCHEMAS: simulate.py
# Simulation Engine schemas.
# SimulationComparison holds the before/after/delta that UI renders.
# =============================================

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ScenarioTypeSchema(BaseModel):
    """A scenario template category."""
    id:   str
    label: str
    desc:  str
    icon:  str


class SimulationMetrics(BaseModel):
    """Metrics at a specific simulation point (baseline or modified)."""
    avg_delay_minutes:  float
    throughput_vph:     int     # vehicles per hour
    co2_tonnes_day:     float
    los_distribution:   Dict[str, float]   # {"A": 0.36, "B": 0.23, ...}


class SimulationComparison(BaseModel):
    """
    Before / After comparison produced by the Simulation Engine.
    Delta fields show the improvement (negative = better for delay/emissions).
    """
    scenario:           str
    baseline:           SimulationMetrics
    modified:           SimulationMetrics
    delta_delay:        float       # modified - baseline (negative = improvement)
    delta_throughput:   float       # modified - baseline (positive = improvement)
    delta_co2:          float       # modified - baseline (negative = improvement)
    delta_delay_pct:    str         # e.g. "-28%"
    delta_throughput_pct: str       # e.g. "+22%"
    delta_co2_pct:      str         # e.g. "-34%"


class SavedScenario(BaseModel):
    """A completed simulation scenario."""
    id:                 str
    name:               str
    type:               str
    status:             str
    iterations:         int
    co2_impact:         str
    delay_impact:       str
    throughput_impact:  str
    date:               str
    ai_rank:            int
    comparison:         Optional[SimulationComparison] = None


class SimulationRunResult(BaseModel):
    """Result of a freshly run simulation."""
    id:              str
    status:          str
    iterations:      int
    comparison:      SimulationComparison
    processing_time: str
    completed_at:    str


class SimulateResponse(BaseModel):
    """Full simulate page payload."""
    scenario_types:  List[ScenarioTypeSchema]
    saved_scenarios: List[SavedScenario]
    chart_data:      List[Dict[str, Any]]   # For the recharts comparison chart
