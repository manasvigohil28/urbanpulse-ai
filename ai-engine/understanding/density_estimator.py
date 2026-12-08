"""
UrbanPulse AI — Module 5: Density Estimator
=============================================
Input:  VehicleCounts, LaneStats, frame geometry
Output: DensityStats (vehicle density, lane density %, road occupancy, congestion %)

Heuristic v1:
  - Lane density:    normalized vehicle count per lane vs. estimated capacity
  - Road occupancy: sum of bounding box areas / frame area × 100
  - Congestion %:   weighted combination of density + occupancy
  Confidence: 0.70

Future v2:
  Replace _compute_lane_density() with:
  - Real road length from GIS data (m² road area calculation)
  - Per-lane vehicle density with calibrated homography
"""

from __future__ import annotations

from typing import List

from shared.schemas.observation import (
    DensityStats, LaneStats, TrackedObject, VehicleCounts
)
from vision.config import IntersectionConfig


class DensityEstimator:
    """
    Estimates traffic density from vehicle counts and spatial distribution.

    Stateless — computes density purely from current window data.
    One DensityEstimator per intersection.
    """

    # Estimated max vehicles per lane before road is "saturated"
    MAX_VEHICLES_PER_LANE = 8

    def __init__(self, intersection_config: IntersectionConfig):
        self._lane_count = intersection_config.lane_count
        self._lane_width = intersection_config.lane_width_m

    def estimate(
        self,
        counts: VehicleCounts,
        lane_stats: LaneStats,
        tracked_objects: List[TrackedObject],
        frame_width: int = 640,
        frame_height: int = 480,
    ) -> DensityStats:
        """
        Compute density metrics from current observation window data.

        Args:
            counts:          VehicleCounts from VehicleCounter
            lane_stats:      LaneStats from LaneEstimator
            tracked_objects: Current frame's tracked vehicles (for bbox area)
            frame_width:     Frame width in pixels
            frame_height:    Frame height in pixels

        Returns:
            DensityStats with density, lane_density, occupancy, congestion%.
        """
        if counts.total == 0:
            return DensityStats(
                vehicle_density=0.0,
                lane_density=0.0,
                road_occupancy=0.0,
                congestion_percent=0.0,
                confidence=0.70,
            )

        # ── 1. Road Occupancy (bbox area / frame area) ──────────────────────
        frame_area = frame_width * frame_height
        if tracked_objects and frame_area > 0:
            total_bbox = sum(obj.bbox_area for obj in tracked_objects)
            road_occupancy = min(100.0, (total_bbox / frame_area) * 100.0)
        else:
            road_occupancy = lane_stats.occupancy_percent

        # ── 2. Lane Density % ───────────────────────────────────────────────
        lane_density = self._compute_lane_density(counts.total)

        # ── 3. Vehicle Density (vehicles/km² approximation) ─────────────────
        vehicle_density = self._compute_vehicle_density(
            counts.total, frame_width, frame_height
        )

        # ── 4. Congestion % (composite metric) ──────────────────────────────
        congestion_percent = self._compute_congestion_percent(
            lane_density, road_occupancy
        )

        return DensityStats(
            vehicle_density=round(vehicle_density, 1),
            lane_density=round(lane_density, 1),
            road_occupancy=round(road_occupancy, 1),
            congestion_percent=round(congestion_percent, 1),
            confidence=0.70,
        )

    def _compute_lane_density(self, total_vehicles: int) -> float:
        """
        Heuristic v1: what % of estimated road capacity is filled?
        capacity = lane_count × MAX_VEHICLES_PER_LANE

        REPLACEMENT POINT: use actual road length and measured vehicle spacing.
        """
        capacity = self._lane_count * self.MAX_VEHICLES_PER_LANE
        if capacity <= 0:
            return 0.0
        return min(100.0, (total_vehicles / capacity) * 100.0)

    def _compute_vehicle_density(
        self, total_vehicles: int, frame_width: int, frame_height: int
    ) -> float:
        """
        Approximated vehicles/km².
        Uses pixel_area → estimated road_area in m² via lane geometry.
        """
        # Approximate road length visible (heuristic: frame_height ≈ 50m of road)
        road_length_m  = frame_height * 0.1   # 1 pixel ≈ 10cm height
        road_width_m   = self._lane_count * self._lane_width
        road_area_km2  = (road_length_m * road_width_m) / 1e6
        if road_area_km2 <= 0:
            return 0.0
        return min(10000.0, total_vehicles / road_area_km2)

    def _compute_congestion_percent(
        self, lane_density: float, road_occupancy: float
    ) -> float:
        """
        Composite congestion metric: 70% lane density + 30% road occupancy.
        Capped at 100%.
        """
        return min(100.0, lane_density * 0.70 + road_occupancy * 0.30)
