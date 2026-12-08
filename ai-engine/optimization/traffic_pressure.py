"""
UrbanPulse AI — Traffic Pressure Engine
=======================================
Calculates a 0-100 pressure score for an intersection approach
based on queue, density, prediction risk, and incidents.
"""
from typing import Dict, List
from shared.schemas.prediction import PredictedIntersectionSnapshot

class TrafficPressureEngine:
    def calculate_pressure(self, snapshot: PredictedIntersectionSnapshot) -> float:
        """
        Calculate total traffic pressure (0-100).
        Higher pressure demands longer overall green times or prioritization.
        """
        obs = snapshot.observation
        pred15 = snapshot.prediction.prediction_15min
        
        # 1. Base pressure from current density
        base = obs.lane_density * 0.4
        
        # 2. Queue pressure
        q_pressure = min(30.0, obs.queue_length * 2.0)
        
        # 3. Future risk pressure
        risk_map = {"LOW": 0, "MEDIUM": 10, "HIGH": 20, "CRITICAL": 30}
        future_risk = risk_map.get(pred15.risk_level.value, 0)
        
        # 4. Emergency multiplier
        emergency = 20 if any(i == "Emergency Vehicle" for i in obs.incidents) else 0
        
        total = base + q_pressure + future_risk + emergency
        return min(100.0, max(0.0, total))
        
    def get_priority(self, pressure: float) -> str:
        if pressure >= 85: return "CRITICAL"
        if pressure >= 60: return "HIGH"
        if pressure >= 30: return "MEDIUM"
        return "LOW"
