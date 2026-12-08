"""
UrbanPulse AI — Module 4: Queue Estimator
===========================================
Input:  list[TrackedObject], stop_line_y (from IntersectionConfig)
Output: QueueStats (length, growth rate, severity)

Heuristic v1:
  A vehicle is "in queue" if:
    1. Its center_y is within QUEUE_ZONE_PX pixels above the stop line
    2. Its speed is below STOPPED_SPEED_THRESHOLD km/h

  Queue growth rate = (current_queue - prev_queue) per second.
  Confidence: 0.65 (stop-line position is a pixel estimate, not GPS-calibrated)

Future v2:
  Replace _is_in_queue() with:
  - Homography-corrected stop line in real-world coordinates
  - Per-lane queue measurement with individual lane stop lines
"""

from __future__ import annotations

from collections import deque
from typing import Dict, List

from shared.schemas.observation import QueueSeverity, QueueStats, TrackedObject
from vision.config import IntersectionConfig


class QueueEstimator:
    """
    Estimates queue length and severity at the stop line.

    State: maintains queue history for growth rate calculation.
    One QueueEstimator per intersection.
    """

    STOPPED_SPEED_THRESHOLD_PX = 1.5   # pixels/frame below which vehicle is "stopped"
    QUEUE_ZONE_PX              = 200   # pixels above stop_line_y considered "queue zone"

    # Severity thresholds (vehicles in queue)
    SEVERITY_LOW      = 3
    SEVERITY_MEDIUM   = 7
    SEVERITY_HIGH     = 12
    SEVERITY_CRITICAL = 18

    def __init__(self, intersection_config: IntersectionConfig, fps: float = 30.0):
        self._stop_line_y   = intersection_config.stop_line_y
        self._fps           = fps
        self._queue_history = deque(maxlen=30)   # rolling queue lengths for growth rate
        self._frame_count   = 0

    def estimate(self, tracked_objects: List[TrackedObject]) -> QueueStats:
        """
        Estimate queue at the stop line for the current frame.

        Args:
            tracked_objects:  Vehicles in the current frame

        Returns:
            QueueStats with queue_length, growth_rate, severity, confidence.
        """
        self._frame_count += 1

        # Count vehicles in queue zone
        queue_vehicles = [
            obj for obj in tracked_objects
            if self._is_in_queue(obj)
        ]
        queue_length = len(queue_vehicles)
        self._queue_history.append(queue_length)

        # Growth rate: change per second using recent history
        growth_rate = self._compute_growth_rate()

        severity = self._classify_severity(queue_length, growth_rate)

        return QueueStats(
            queue_length=queue_length,
            queue_growth_rate=round(growth_rate, 2),
            severity=severity,
            confidence=0.65,
        )

    def _is_in_queue(self, obj: TrackedObject) -> bool:
        """
        Heuristic v1: vehicle is in queue if near stop line and slow.

        REPLACEMENT POINT: replace with homography-corrected zone check.
        """
        cy = obj.center[1]
        in_zone = (
            cy >= self._stop_line_y - self.QUEUE_ZONE_PX
            and cy <= self._stop_line_y + 40   # a little past stop line
        )
        is_slow = obj.speed_px_per_frame < self.STOPPED_SPEED_THRESHOLD_PX
        return in_zone and is_slow

    def _compute_growth_rate(self) -> float:
        """
        Vehicles-per-second queue growth rate.
        Positive = growing, negative = shrinking.
        """
        if len(self._queue_history) < 2:
            return 0.0
        # Compare current to 5 frames ago (or earliest available)
        lookback = min(5, len(self._queue_history) - 1)
        delta = self._queue_history[-1] - self._queue_history[-1 - lookback]
        time_delta_s = lookback / self._fps if self._fps > 0 else 1.0
        return delta / time_delta_s if time_delta_s > 0 else 0.0

    def _classify_severity(self, queue_length: int, growth_rate: float) -> QueueSeverity:
        """
        Classify queue severity.
        Growth rate adds one level of urgency if rapidly increasing.
        """
        if queue_length >= self.SEVERITY_CRITICAL:
            return QueueSeverity.CRITICAL
        if queue_length >= self.SEVERITY_HIGH or (
            queue_length >= self.SEVERITY_MEDIUM and growth_rate > 1.0
        ):
            return QueueSeverity.HIGH
        if queue_length >= self.SEVERITY_MEDIUM:
            return QueueSeverity.MEDIUM
        return QueueSeverity.LOW
