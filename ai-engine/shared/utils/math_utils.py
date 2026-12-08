"""
UrbanPulse AI — Math Utilities
================================
Pure mathematical helpers for the Traffic Understanding Engine.
No side effects. Independently testable.
"""

from __future__ import annotations

import math
from typing import List, Tuple, Dict, Optional


def pixel_displacement(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
) -> float:
    """Euclidean distance between two pixel coordinates."""
    return math.sqrt((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2)


def pixels_to_meters(pixels: float, pixel_to_meter: float) -> float:
    """
    Convert pixel distance to meters using the calibration ratio.
    pixel_to_meter: metres per pixel (e.g. 0.05 → 1 pixel = 5cm)
    """
    return pixels * pixel_to_meter


def speed_px_to_kmh(
    displacement_px: float,
    fps: float,
    pixel_to_meter: float,
) -> float:
    """
    Convert per-frame pixel displacement to km/h.

    Formula:
      speed_m_s = displacement_px * pixel_to_meter * fps
      speed_kmh = speed_m_s * 3.6
    """
    if fps <= 0:
        return 0.0
    speed_m_s = displacement_px * pixel_to_meter * fps
    return speed_m_s * 3.6


def velocity_vector(
    prev_center: Tuple[float, float],
    curr_center: Tuple[float, float],
) -> Tuple[float, float]:
    """Returns (vx, vy) velocity in pixels/frame."""
    return (curr_center[0] - prev_center[0], curr_center[1] - prev_center[1])


def smooth_speed(speed_history: List[float], window: int = 5) -> float:
    """
    Exponential moving average of speed to reduce jitter.
    Returns the smoothed speed value.
    """
    if not speed_history:
        return 0.0
    recent = speed_history[-window:]
    weights = [0.5 ** (len(recent) - 1 - i) for i in range(len(recent))]
    total_weight = sum(weights)
    return sum(s * w for s, w in zip(recent, weights)) / total_weight


def compute_bbox_area(x1: float, y1: float, x2: float, y2: float) -> float:
    """Area of a bounding box in pixels²."""
    return max(0.0, (x2 - x1) * (y2 - y1))


def road_occupancy_percent(
    bbox_areas: List[float],
    frame_area: int,
) -> float:
    """
    Percentage of frame area covered by vehicle bounding boxes.
    Approximates road occupancy. Capped at 100%.
    """
    if frame_area <= 0 or not bbox_areas:
        return 0.0
    total = sum(bbox_areas)
    return min(100.0, (total / frame_area) * 100.0)


def assign_lane(
    center_x: float,
    frame_width: int,
    lane_count: int,
) -> int:
    """
    Heuristic v1: assign a lane ID (1-indexed) by dividing frame width equally.
    Future: replace with homography-corrected lane polygon masks.
    """
    if lane_count <= 0 or frame_width <= 0:
        return 1
    lane_width_px = frame_width / lane_count
    lane_id = int(center_x / lane_width_px) + 1
    return max(1, min(lane_id, lane_count))


def compute_density_score(
    vehicle_count: int,
    frame_area: int,
    lane_count: int,
    scale: float = 1e6,
) -> float:
    """
    Normalized vehicle density score (0–100).
    Heuristic v1: vehicles per scaled area unit.
    Future: use actual road geometry from GIS data.
    """
    if frame_area <= 0 or lane_count <= 0:
        return 0.0
    raw = (vehicle_count / (frame_area / scale)) * lane_count
    return min(100.0, raw)


def compute_weighted_confidence(
    confidences: List[float],
    weights: Optional[List[float]] = None,
) -> float:
    """
    Weighted average of module confidence scores.
    Default weights are equal.
    """
    if not confidences:
        return 0.0
    if weights is None:
        weights = [1.0] * len(confidences)
    total_w = sum(weights)
    if total_w == 0:
        return 0.0
    return sum(c * w for c, w in zip(confidences, weights)) / total_w


def compute_city_health_score(
    los_grades: List[str],
    speeds: List[float],
    speed_limits: List[float],
) -> float:
    """
    City health score 0–100.
    Combines LOS grades and speed ratios across all intersections.
    """
    LOS_SCORES = {"A": 100, "B": 80, "C": 60, "D": 40, "E": 20, "F": 0}
    if not los_grades:
        return 50.0

    los_component = sum(LOS_SCORES.get(g, 0) for g in los_grades) / len(los_grades)

    speed_component = 0.0
    if speeds and speed_limits and len(speeds) == len(speed_limits):
        ratios = [
            min(1.0, spd / lim) if lim > 0 else 0.0
            for spd, lim in zip(speeds, speed_limits)
        ]
        speed_component = (sum(ratios) / len(ratios)) * 100

    # 60% LOS weight, 40% speed ratio weight
    return round(los_component * 0.6 + speed_component * 0.4, 1)
