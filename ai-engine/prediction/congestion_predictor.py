"""
UrbanPulse AI — Congestion Predictor
====================================
Predicts LOS, density, congestion probability, and risk level.
Uses rule-based heuristics that can be swapped for ML later.
"""
from typing import Dict

from shared.schemas.prediction import RiskLevel


class CongestionPredictor:
    def predict(self, features: Dict[str, float], growth_rates: Dict[str, float], time_offset_min: int) -> Dict[str, any]:
        current_density = features["lane_density"]
        current_speed = features["average_speed"]
        
        # Simple projection based on growth rates
        # Assume growth rate is per historical window span (approx 30s)
        # We project to `time_offset_min` minutes.
        multiplier = (time_offset_min * 60) / 30.0  # windows in that timeframe
        
        # Dampen the multiplier for further horizons to prevent impossible values
        dampening = 0.5 if time_offset_min > 5 else 0.8
        
        pred_density = current_density + (growth_rates["density"] * multiplier * dampening)
        pred_density = max(0.0, min(100.0, pred_density))
        
        # Congestion probability based on projected density
        prob = pred_density / 100.0
        # Add penalty if incidents are present
        if features["incident_count"] > 0:
            prob = min(1.0, prob + 0.2)

        risk_level = self._get_risk_level(prob)
        los = self._estimate_los(pred_density)
        
        return {
            "future_density_percent": round(pred_density, 1),
            "congestion_probability": round(prob, 2),
            "risk_level": risk_level,
            "future_los": los
        }

    def _get_risk_level(self, prob: float) -> RiskLevel:
        if prob < 0.2:
            return RiskLevel.LOW
        if prob < 0.5:
            return RiskLevel.MEDIUM
        if prob < 0.8:
            return RiskLevel.HIGH
        return RiskLevel.CRITICAL

    def _estimate_los(self, density: float) -> str:
        if density < 20: return "A"
        if density < 40: return "B"
        if density < 60: return "C"
        if density < 80: return "D"
        if density < 95: return "E"
        return "F"
