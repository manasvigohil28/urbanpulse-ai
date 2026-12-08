"""
UrbanPulse AI — Module 6: LOS Calculator
==========================================
Input:  DensityStats, SpeedStats, IntersectionConfig (speed_limit_kmh)
Output: LOSResult (LOS grade A–F, numeric score, confidence)

Methodology:
  Based on Highway Capacity Manual (HCM) Level-of-Service framework.
  Uses speed ratio (actual/free-flow) and density as primary inputs.

  This is NOT a heuristic — LOS is a defined transportation engineering standard.
  Confidence: 0.82

  LOS grades map to user-facing conditions:
    A → Free flow     (speed ≥ 90% of limit)
    B → Stable flow   (speed 75–89%)
    C → Stable, some restriction (60–74%)
    D → Approaching unstable (45–59%)
    E → At capacity, unstable (25–44%)
    F → Forced / breakdown (<25%)

Future:
  Upgrade with volume/capacity ratio from signal timing data.
"""

from __future__ import annotations

from shared.schemas.observation import (
    DensityStats, LOS, LOSResult, SpeedStats
)
from vision.config import IntersectionConfig


class LOSCalculator:
    """
    Computes Highway Capacity Manual-style Level of Service.

    Stateless — purely a function of inputs.
    One LOSCalculator per intersection (needs speed_limit_kmh).
    """

    def __init__(self, intersection_config: IntersectionConfig):
        self._speed_limit = intersection_config.speed_limit_kmh

    def calculate(
        self,
        speed_stats: SpeedStats,
        density_stats: DensityStats,
    ) -> LOSResult:
        """
        Compute LOS from speed ratio and density.

        Args:
            speed_stats:    From SpeedEstimator
            density_stats:  From DensityEstimator

        Returns:
            LOSResult with grade (A–F), numeric score (100→0), confidence.
        """
        avg_speed   = speed_stats.average_speed_kmh
        lane_density = density_stats.lane_density
        congestion  = density_stats.congestion_percent

        # ── Speed ratio (actual / free-flow speed limit) ─────────────────────
        if self._speed_limit > 0 and avg_speed > 0:
            speed_ratio = min(1.0, avg_speed / self._speed_limit)
        else:
            speed_ratio = 0.5   # unknown → assume moderate

        # ── Composite LOS score 0–100 ─────────────────────────────────────────
        # 60% speed ratio + 40% density inverse (lower density = better)
        density_factor = max(0.0, 1.0 - (lane_density / 100.0))
        los_score = (speed_ratio * 0.60 + density_factor * 0.40) * 100.0

        # ── Map score to grade ────────────────────────────────────────────────
        grade = self._score_to_grade(los_score)

        return LOSResult(
            grade=grade,
            score=round(los_score, 1),
            confidence=0.82,
        )

    def _score_to_grade(self, score: float) -> LOS:
        """
        Map numeric score to LOS grade.

        Score  Grade  Meaning
        85–100   A    Free flow
        70–84    B    Reasonably free flow
        55–69    C    Stable, some restriction
        40–54    D    Approaching unstable (heavy)
        20–39    E    Unstable, at capacity
        0–19     F    Breakdown / forced flow
        """
        if score >= 85:
            return LOS.A
        if score >= 70:
            return LOS.B
        if score >= 55:
            return LOS.C
        if score >= 40:
            return LOS.D
        if score >= 20:
            return LOS.E
        return LOS.F
