"""
UrbanPulse AI — CityState Aggregator
=======================================
Aggregates ObservationResults from ALL intersections into one CityState.

This is the top-level output of the entire AI Engine.
The Prediction Engine will consume CityState, not individual ObservationResults.
The Optimization Engine will optimize CityState, not one junction.
"""

from __future__ import annotations

import datetime
import logging
from typing import Dict, List, Optional

from shared.schemas.observation import (
    CityState, IntersectionSnapshot, LOS, ObservationResult,
    ProcessingStats, RoadMetadata
)
from shared.utils.math_utils import compute_city_health_score
from vision.config import IntersectionConfig

logger = logging.getLogger(__name__)


class CityStateAggregator:
    """
    Collects one ObservationResult per intersection and assembles CityState.

    Usage:
        aggregator = CityStateAggregator(intersection_configs)
        aggregator.update("SG Highway Junction", obs_result, stats)
        aggregator.update("Iskcon Crossroad", obs_result, stats)
        city_state = aggregator.emit()   # → CityState
    """

    def __init__(self, intersection_configs: List[IntersectionConfig]):
        self._configs: Dict[str, IntersectionConfig] = {
            cfg.name: cfg for cfg in intersection_configs
        }
        self._latest: Dict[str, ObservationResult] = {}
        self._latest_stats: Dict[str, ProcessingStats] = {}

    def update(
        self,
        intersection_name: str,
        observation: ObservationResult,
        stats: Optional[ProcessingStats] = None,
    ) -> None:
        """Store the latest observation for one intersection."""
        self._latest[intersection_name] = observation
        if stats is not None:
            self._latest_stats[intersection_name] = stats

    def emit(self) -> Optional[CityState]:
        """
        Assemble CityState from all available intersection observations.
        Returns None if no observations have been received yet.
        """
        if not self._latest:
            return None

        snapshots: List[IntersectionSnapshot] = []
        los_grades: List[str] = []
        speeds: List[float] = []
        speed_limits: List[float] = []
        total_vehicles = 0
        critical: List[str] = []

        for name, obs in self._latest.items():
            cfg = self._configs.get(name)
            road_meta = self._build_road_metadata(cfg) if cfg else RoadMetadata(
                road_type="arterial", speed_limit_kmh=60, lane_width_m=3.5,
                traffic_direction="bidirectional", zone_type="commercial",
                camera_angle=45, signal_cycle_s=90,
            )

            snapshots.append(IntersectionSnapshot(
                name=name,
                observation=obs,
                road_metadata=road_meta,
            ))

            los_grades.append(obs.los)
            speeds.append(obs.average_speed)
            if cfg:
                speed_limits.append(cfg.speed_limit_kmh)
            total_vehicles += obs.vehicle_count

            if obs.los in ("E", "F"):
                critical.append(name)

        avg_speed = sum(speeds) / len(speeds) if speeds else 0.0
        health = compute_city_health_score(los_grades, speeds, speed_limits)
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

        city_state = CityState(
            timestamp=timestamp,
            city_health_score=health,
            total_vehicles=total_vehicles,
            average_city_speed_kmh=round(avg_speed, 1),
            critical_intersections=critical,
            intersections=snapshots,
            processing_stats=dict(self._latest_stats),
        )

        logger.info(
            f"[CityState] health={health:.1f} | vehicles={total_vehicles} | "
            f"speed={avg_speed:.1f}km/h | critical={critical}"
        )

        return city_state

    def _build_road_metadata(self, cfg: IntersectionConfig) -> RoadMetadata:
        return RoadMetadata(
            road_type=cfg.road_type,
            speed_limit_kmh=cfg.speed_limit_kmh,
            lane_width_m=cfg.lane_width_m,
            traffic_direction=cfg.traffic_direction,
            zone_type=cfg.zone_type,
            camera_angle=cfg.camera_angle,
            signal_cycle_s=cfg.signal_cycle_s,
        )
