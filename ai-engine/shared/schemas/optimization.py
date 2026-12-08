"""
UrbanPulse AI — Optimization Schemas
====================================
Shared schemas for Phase 5 (AI Signal Optimization Engine).
Defines the output structure for the optimized signal timings,
impact estimates, and green-wave coordination.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional
import datetime

from shared.schemas.prediction import PredictedIntersectionSnapshot


@dataclass
class SignalPlan:
    """Timings for the four main approaches in seconds."""
    north_green: int
    south_green: int
    east_green: int
    west_green: int


@dataclass
class CoordinationPlan:
    """Metadata for synchronizing consecutive intersections (Green Wave)."""
    green_wave: bool
    next_intersection: Optional[str]
    recommended_speed_kmh: Optional[float]
    offset_seconds: int = 0


@dataclass
class ImpactEstimate:
    """Quantified expected improvements from applying the optimized plan."""
    delay_reduction_percent: float
    queue_reduction_percent: float
    fuel_saved_percent: float
    co2_reduction_percent: float
    average_speed_gain_percent: float


@dataclass
class OptimizedIntersection:
    """The full optimization payload for a single intersection."""
    intersection: str
    traffic_pressure: float         # 0-100
    priority: str                   # LOW, MEDIUM, HIGH, CRITICAL
    current_signal_plan: SignalPlan
    optimized_signal_plan: SignalPlan
    coordination: CoordinationPlan
    expected_impact: ImpactEstimate
    reasoning: List[str]

    def to_dict(self) -> dict:
        return {
            "intersection": self.intersection,
            "traffic_pressure": round(self.traffic_pressure, 1),
            "priority": self.priority,
            "current_signal_plan": self.current_signal_plan.__dict__,
            "optimized_signal_plan": self.optimized_signal_plan.__dict__,
            "coordination": self.coordination.__dict__,
            "expected_impact": {
                "delay_reduction_percent": round(self.expected_impact.delay_reduction_percent, 1),
                "queue_reduction_percent": round(self.expected_impact.queue_reduction_percent, 1),
                "fuel_saved_percent": round(self.expected_impact.fuel_saved_percent, 1),
                "co2_reduction_percent": round(self.expected_impact.co2_reduction_percent, 1),
                "average_speed_gain_percent": round(self.expected_impact.average_speed_gain_percent, 1),
            },
            "reasoning": self.reasoning
        }


@dataclass
class OptimizationSummary:
    """Executive AI Mission Brief for the dashboard."""
    signals_optimized: int
    highest_priority_intersection: str
    expected_city_delay_reduction: float
    expected_city_co2_reduction: float
    green_wave_enabled: bool

    def to_dict(self) -> dict:
        return {
            "signals_optimized": self.signals_optimized,
            "highest_priority_intersection": self.highest_priority_intersection,
            "expected_city_delay_reduction": round(self.expected_city_delay_reduction, 1),
            "expected_city_co2_reduction": round(self.expected_city_co2_reduction, 1),
            "green_wave_enabled": self.green_wave_enabled
        }


@dataclass
class OptimizedCitySignals:
    """
    The final output of Phase 5.
    Contains the fully actionable optimized plans for the entire city.
    """
    timestamp: str
    summary: OptimizationSummary
    intersections: List[OptimizedIntersection]

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "summary": self.summary.to_dict(),
            "intersections": [inter.to_dict() for inter in self.intersections]
        }
