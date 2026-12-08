"""
UrbanPulse AI — Speed Predictor
===============================
Predicts average speed trends based on historical change rates.
"""
from typing import Dict

class SpeedPredictor:
    def predict(self, features: Dict[str, float], growth_rates: Dict[str, float], time_offset_min: int) -> Dict[str, any]:
        current_speed = features["average_speed"]
        
        multiplier = (time_offset_min * 60) / 30.0
        dampening = 0.5 if time_offset_min > 5 else 0.8
        
        pred_speed = current_speed + (growth_rates["speed"] * multiplier * dampening)
        pred_speed = max(0.0, min(80.0, pred_speed))  # cap at reasonable max
        
        return {
            "future_speed_kmh": round(pred_speed, 1)
        }
