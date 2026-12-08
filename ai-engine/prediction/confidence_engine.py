"""
UrbanPulse AI — Confidence Engine
=================================
Calculates confidence breakdown metrics based on data stability and prediction variance.
"""
from typing import Dict
from shared.schemas.prediction import PredictionConfidence

class ConfidenceEngine:
    def calculate(self, features: Dict[str, float], growth_rates: Dict[str, float], time_offset_min: int, history_len: int) -> PredictionConfidence:
        # History quality: more history = more confident
        hist_qual = min(1.0, history_len / 20.0)
        
        # Stability: highly fluctuating metrics lower confidence
        volatility = abs(growth_rates["density"]) + abs(growth_rates["speed"])
        stab = max(0.0, 1.0 - (volatility / 50.0))
        
        # Sensor quality: (Placeholder) normally from camera feed reliability
        sens_qual = 0.95
        
        # Further time horizon reduces confidence
        horizon_penalty = time_offset_min / 60.0 # 5m=0.08, 15m=0.25
        
        overall = (hist_qual * 0.4 + stab * 0.4 + sens_qual * 0.2) - horizon_penalty
        overall = max(0.1, min(0.99, overall))
        
        return PredictionConfidence(
            overall_score=round(overall, 2),
            confidence_breakdown={
                "history_quality": round(hist_qual, 2),
                "prediction_stability": round(stab, 2),
                "sensor_quality": round(sens_qual, 2)
            }
        )
