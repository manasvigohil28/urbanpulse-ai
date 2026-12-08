"""
UrbanPulse AI — Coordination Engine (Green Wave)
================================================
Synchronizes consecutive intersections to allow continuous flow.
"""
from typing import List, Optional
from shared.schemas.prediction import PredictedIntersectionSnapshot
from shared.schemas.optimization import CoordinationPlan

class CoordinationEngine:
    def evaluate(self, snapshot: PredictedIntersectionSnapshot, all_snapshots: List[PredictedIntersectionSnapshot]) -> CoordinationPlan:
        """
        Determines if this intersection should be part of a Green Wave.
        """
        # Very simple corridor logic based on names.
        # SG Highway Junction -> Iskcon Crossroad
        corridor = {
            "SG Highway Junction": "Iskcon Crossroad",
            "Iskcon Crossroad": None,
            "Nehru Bridge": None,
            "Helmet Circle": None
        }
        
        next_int = corridor.get(snapshot.name)
        if not next_int:
            return CoordinationPlan(green_wave=False, next_intersection=None, recommended_speed_kmh=None)
            
        # Check if the next intersection is also congested
        next_snap = next((s for s in all_snapshots if s.name == next_int), None)
        if next_snap and next_snap.prediction.prediction_15min.risk_level.value in ["HIGH", "CRITICAL"]:
            # Both are congested, enable Green Wave to flush traffic
            return CoordinationPlan(
                green_wave=True,
                next_intersection=next_int,
                recommended_speed_kmh=45.0, # Synchronized speed
                offset_seconds=15 # Time delay for the wave
            )
            
        return CoordinationPlan(green_wave=False, next_intersection=None, recommended_speed_kmh=None)
