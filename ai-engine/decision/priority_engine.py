"""
UrbanPulse AI — Priority Engine
===============================
Scores the mission urgency based on emergency vehicles and traffic pressure.
"""
from shared.schemas.optimization import OptimizedCitySignals

class PriorityEngine:
    def score(self, optimized_signals: OptimizedCitySignals) -> tuple[float, str]:
        max_pressure = max([int.traffic_pressure for int in optimized_signals.intersections] + [0])
        
        # Base priority off max pressure
        score = max_pressure
        
        # Check for emergencies
        for o_int in optimized_signals.intersections:
            if "Emergency Vehicle" in o_int.reasoning:  # Simplistic check
                score = max(score, 100.0)
                
        if score >= 90:
            return score, "CRITICAL"
        if score >= 75:
            return score, "HIGH"
        if score >= 40:
            return score, "MEDIUM"
        return score, "LOW"
