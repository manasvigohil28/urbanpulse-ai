"""
UrbanPulse AI — Module 2: Lane Estimator
==========================================
Input:  list[TrackedObject], frame geometry, lane_count
Output: LaneStats (occupancy %, vehicles/lane, congestion per lane, utilization)

Heuristic v1:
  Lane boundaries are estimated by dividing the frame width equally.
  Confidence: 0.72 (heuristic, frame-width division is approximate)

Future v2:
  Replace with homography-corrected lane polygon masks from GIS/camera calibration.
  The _estimate_lane_id() method is the single replacement point.
"""

from __future__ import annotations

from collections import defaultdict
from typing import List

from shared.schemas.observation import LaneStats, TrackedObject
from shared.utils.math_utils import assign_lane
from vision.config import IntersectionConfig


class LaneEstimator:
    """
    Estimates per-lane traffic metrics from tracked vehicle positions.

    One LaneEstimator per intersection (knows the lane geometry).
    """

    # Threshold: fraction of lane capacity that triggers congestion flag
    CONGESTION_THRESHOLD_FRACTION = 0.6   # 60% of estimated lane capacity

    def __init__(self, intersection_config: IntersectionConfig):
        self._lane_count  = intersection_config.lane_count
        self._frame_width = 640   # updated per-frame if available

    def estimate(
        self,
        tracked_objects: List[TrackedObject],
        frame_width: int = 640,
        frame_height: int = 480,
    ) -> LaneStats:
        """
        Estimate lane statistics from the last frame's tracked objects.

        Args:
            tracked_objects:  All vehicles currently visible (NOT deduplicated —
                              use per-frame objects, not whole-window flat list)
            frame_width:      Width of the source frame in pixels
            frame_height:     Height of the source frame in pixels

        Returns:
            LaneStats with occupancy, vehicles/lane, congestion flags, utilization.
        """
        if not tracked_objects or self._lane_count <= 0:
            return LaneStats(
                occupancy_percent=0.0,
                vehicles_per_lane={i + 1: 0 for i in range(self._lane_count)},
                congestion_per_lane={i + 1: False for i in range(self._lane_count)},
                road_utilization=0.0,
                confidence=0.72,
            )

        self._frame_width = frame_width

        # ── 1. Count vehicles per lane ─────────────────────────────────────
        lane_counts: dict[int, int] = defaultdict(int)
        for obj in tracked_objects:
            lane_id = self._estimate_lane_id(obj.center[0], frame_width)
            lane_counts[lane_id] += 1

        vehicles_per_lane = {i + 1: lane_counts.get(i + 1, 0) for i in range(self._lane_count)}

        # ── 2. Congestion per lane ─────────────────────────────────────────
        # Heuristic capacity: ~5 vehicles per lane per frame is heavy
        lane_capacity_est = 5
        congestion_per_lane = {
            lid: count >= int(lane_capacity_est * self.CONGESTION_THRESHOLD_FRACTION)
            for lid, count in vehicles_per_lane.items()
        }

        # ── 3. Occupancy % (fraction of total frame area covered by bboxes)
        total_bbox_area = sum(obj.bbox_area for obj in tracked_objects)
        frame_area = frame_width * frame_height
        occupancy_percent = min(100.0, (total_bbox_area / frame_area) * 100.0) if frame_area > 0 else 0.0

        # ── 4. Road utilization (fraction of lanes that have any vehicles)
        occupied_lanes = sum(1 for c in vehicles_per_lane.values() if c > 0)
        road_utilization = (occupied_lanes / self._lane_count) * 100.0

        return LaneStats(
            occupancy_percent=round(occupancy_percent, 1),
            vehicles_per_lane=vehicles_per_lane,
            congestion_per_lane=congestion_per_lane,
            road_utilization=round(road_utilization, 1),
            confidence=0.72,
        )

    def _estimate_lane_id(self, center_x: float, frame_width: int) -> int:
        """
        Heuristic v1: divide frame width equally into lanes.

        REPLACEMENT POINT: swap this method for a polygon-based classifier
        using camera homography + actual lane markings.
        """
        return assign_lane(center_x, frame_width, self._lane_count)
