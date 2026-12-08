"""
UrbanPulse AI — Queue Predictor
===============================
Predicts queue lengths and severities using simple heuristics.
"""
from typing import Dict

class QueuePredictor:
    def predict(self, features: Dict[str, float], growth_rates: Dict[str, float], time_offset_min: int) -> Dict[str, any]:
        current_queue = features["queue_length"]
        
        multiplier = (time_offset_min * 60) / 30.0
        dampening = 0.5 if time_offset_min > 5 else 0.8
        
        pred_queue = current_queue + (growth_rates["queue"] * multiplier * dampening)
        pred_queue = max(0.0, pred_queue)
        
        return {
            "future_queue_length": int(round(pred_queue)),
            "severity": self._get_severity(pred_queue)
        }

    def _get_severity(self, queue_len: float) -> str:
        if queue_len < 3: return "LOW"
        if queue_len < 7: return "MEDIUM"
        if queue_len < 12: return "HIGH"
        return "CRITICAL"
