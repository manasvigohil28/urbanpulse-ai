"""
UrbanPulse AI — Prediction Feature Builder
==========================================
Extracts numerical features from an ObservationResult.
Prepares the data vector for future ML models.
"""
from typing import Dict, Any

from shared.schemas.observation import ObservationResult
from shared.schemas.prediction import PredictionMetadata


class FeatureBuilder:
    def build_features(self, obs: ObservationResult) -> Dict[str, float]:
        """
        Convert ObservationResult into a flat numerical feature dictionary.
        This provides a standardized input for predictor modules.
        """
        features: Dict[str, float] = {
            "vehicle_count": float(obs.vehicle_count),
            "cars": float(obs.cars),
            "bikes": float(obs.bikes),
            "buses": float(obs.buses),
            "trucks": float(obs.trucks),
            "average_speed": obs.average_speed,
            "queue_length": float(obs.queue_length),
            "lane_density": obs.lane_density,
            "incident_count": float(len(obs.incidents)),
            
            # Additional computed/extracted features
            "heavy_vehicle_ratio": self._compute_ratio(obs.trucks + obs.buses, obs.vehicle_count),
            "two_wheeler_ratio": self._compute_ratio(obs.bikes, obs.vehicle_count),
            
            # Placeholders for external context (time, weather, events)
            "time_of_day_hour": 17.0,   # Mocked for deterministic output
            "is_weekend": 0.0,
            "weather_severity": 0.0,
        }
        
        # Add detailed stats if available
        if obs.density_stats:
            features["road_occupancy"] = obs.density_stats.road_occupancy
            features["congestion_percent"] = obs.density_stats.congestion_percent
        else:
            features["road_occupancy"] = obs.lane_density
            features["congestion_percent"] = obs.lane_density

        return features

    def _compute_ratio(self, part: int, total: int) -> float:
        if total == 0:
            return 0.0
        return float(part) / float(total)
