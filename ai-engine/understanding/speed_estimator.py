"""
UrbanPulse AI — Module 3: Speed Estimator
===========================================
Input:  list[TrackedObject] (stateful — tracks history across frames)
Output: SpeedStats (average speed km/h, per-vehicle speed, flow rate)

Heuristic v1:
  Speed = pixel displacement per frame × pixel_to_meter × fps × 3.6 (→ km/h)
  Uses exponential moving average to reduce jitter.
  Confidence: 0.68 (pixel measurement ≠ ground truth; angle + calibration affect accuracy)

Future v2:
  Replace _compute_speed_kmh() with:
  - Optical flow estimation (more accurate)
  - LiDAR fusion (most accurate)
  - Homography-corrected ground-plane displacement
"""

from __future__ import annotations

import math
from collections import defaultdict, deque
from typing import Dict, List

from shared.schemas.observation import SpeedStats, TrackedObject
from shared.utils.math_utils import speed_px_to_kmh, smooth_speed
from vision.config import IntersectionConfig


class SpeedEstimator:
    """
    Estimates vehicle speeds from ByteTrack velocity vectors.

    State: maintains a speed history deque per track_id for smoothing.
    One SpeedEstimator per intersection.
    """

    SPEED_HISTORY_LEN = 10   # frames of speed history for smoothing

    def __init__(self, intersection_config: IntersectionConfig, fps: float = 30.0):
        self._pixel_to_meter = intersection_config.pixel_to_meter
        self._fps            = fps
        self._speed_limit    = intersection_config.speed_limit_kmh
        # track_id → deque of speed readings (km/h)
        self._speed_history: Dict[int, deque] = defaultdict(
            lambda: deque(maxlen=self.SPEED_HISTORY_LEN)
        )

    def estimate(self, tracked_objects: List[TrackedObject]) -> SpeedStats:
        """
        Estimate speeds from tracked objects.

        Each TrackedObject carries a velocity vector (vx, vy) in pixels/frame
        computed by the Tracker. We convert that to km/h here.

        Args:
            tracked_objects:  Objects from the latest frame (NOT flattened window)

        Returns:
            SpeedStats with average + per-vehicle speeds and flow rate estimate.
        """
        if not tracked_objects:
            return SpeedStats(
                average_speed_kmh=0.0,
                per_vehicle_speed={},
                traffic_flow_rate=0.0,
                confidence=0.68,
            )

        per_vehicle_speed: Dict[int, float] = {}

        for obj in tracked_objects:
            displacement_px = math.sqrt(obj.velocity[0] ** 2 + obj.velocity[1] ** 2)
            raw_speed_kmh   = self._compute_speed_kmh(displacement_px)

            # Smooth using exponential moving average
            self._speed_history[obj.track_id].append(raw_speed_kmh)
            smoothed = smooth_speed(list(self._speed_history[obj.track_id]))
            per_vehicle_speed[obj.track_id] = round(smoothed, 1)

        # Average speed across all visible vehicles
        speeds = list(per_vehicle_speed.values())
        avg_speed = sum(speeds) / len(speeds) if speeds else 0.0

        # Traffic flow rate estimate (vehicles/hour) using speed and density
        # Heuristic: flow = density × speed (fundamental traffic equation)
        # Here we use vehicle count as density proxy
        flow_rate = self._estimate_flow_rate(len(tracked_objects), avg_speed)

        return SpeedStats(
            average_speed_kmh=round(avg_speed, 1),
            per_vehicle_speed=per_vehicle_speed,
            traffic_flow_rate=round(flow_rate, 0),
            confidence=0.68,
        )

    def _compute_speed_kmh(self, displacement_px: float) -> float:
        """
        Heuristic v1: displacement-based speed.

        REPLACEMENT POINT: swap this method with optical flow or LiDAR fusion.
        """
        return speed_px_to_kmh(displacement_px, self._fps, self._pixel_to_meter)

    def _estimate_flow_rate(self, vehicle_count: int, avg_speed_kmh: float) -> float:
        """
        Heuristic: flow rate ≈ vehicle_count × avg_speed × scale_factor
        Very rough approximation. Future: use video-line crossing counts.
        """
        if avg_speed_kmh <= 0 or vehicle_count <= 0:
            return 0.0
        # Density proxy: assume 1 vehicle per 10m
        return vehicle_count * avg_speed_kmh * 3.6  # simplified

    def update_fps(self, fps: float) -> None:
        """Update FPS if the video source reports a different rate."""
        if fps > 0:
            self._fps = fps
