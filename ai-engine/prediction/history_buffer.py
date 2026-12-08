"""
UrbanPulse AI — Prediction History Buffer
=========================================
Maintains a rolling history of ObservationResults per intersection.
Provides trend analysis.
"""
from collections import deque
from typing import List, Dict

from shared.schemas.observation import ObservationResult
from shared.schemas.prediction import TrafficTrend


class HistoryBuffer:
    def __init__(self, max_length: int = 20):
        self.max_length = max_length
        # intersection -> deque of ObservationResult
        self._history: Dict[str, deque] = {}

    def push(self, obs: ObservationResult):
        if obs.intersection not in self._history:
            self._history[obs.intersection] = deque(maxlen=self.max_length)
        self._history[obs.intersection].append(obs)

    def get_history(self, intersection: str) -> List[ObservationResult]:
        return list(self._history.get(intersection, []))

    def get_trend(self, intersection: str) -> TrafficTrend:
        """Analyze recent history to determine traffic trend."""
        history = self.get_history(intersection)
        if len(history) < 3:
            return TrafficTrend.STABLE

        # Look at the last few density and speed metrics
        recent = history[-3:]
        densities = [obs.lane_density for obs in recent]
        speeds = [obs.average_speed for obs in recent]

        density_change = densities[-1] - densities[0]
        speed_change = speeds[-1] - speeds[0]

        if density_change > 15 and speed_change < -5:
            return TrafficTrend.RAPIDLY_WORSENING
        elif density_change > 5 and speed_change < -2:
            return TrafficTrend.WORSENING
        elif density_change < -10 and speed_change > 5:
            return TrafficTrend.RECOVERING
        elif density_change < -3 and speed_change > 2:
            return TrafficTrend.IMPROVING
        
        return TrafficTrend.STABLE

    def get_growth_rates(self, intersection: str) -> Dict[str, float]:
        """Calculate rates of change for key metrics."""
        history = self.get_history(intersection)
        if len(history) < 2:
            return {"queue": 0.0, "density": 0.0, "speed": 0.0}
        
        first = history[0]
        last = history[-1]
        
        # Simple finite difference (per window)
        return {
            "queue": last.queue_length - first.queue_length,
            "density": last.lane_density - first.lane_density,
            "speed": last.average_speed - first.average_speed,
        }
