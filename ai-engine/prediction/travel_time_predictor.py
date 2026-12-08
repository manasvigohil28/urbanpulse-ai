"""
UrbanPulse AI — Travel Time Predictor
=====================================
Estimates intersection travel time based on projected speed and an assumed segment length.
"""
from typing import Dict

class TravelTimePredictor:
    def __init__(self, segment_length_m: float = 200.0):
        self.segment_length_m = segment_length_m

    def predict(self, future_speed_kmh: float) -> float:
        # V = D / T -> T = D / V
        if future_speed_kmh <= 0:
            return 999.9 # essentially stopped
        
        speed_ms = future_speed_kmh / 3.6
        time_s = self.segment_length_m / speed_ms
        return round(time_s, 1)
