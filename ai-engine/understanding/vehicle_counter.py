"""
UrbanPulse AI — Module 1: Vehicle Counter
==========================================
Input:  list[TrackedObject] (from DetectionResult across an observation window)
Output: VehicleCounts with per-type breakdown and distribution %

Confidence: 0.99 — counting is deterministic, no estimation involved.
This module does NOT maintain state. It is purely functional.
"""

from __future__ import annotations

from collections import Counter
from typing import List

from shared.schemas.observation import TrackedObject, VehicleCounts, VehicleType


class VehicleCounter:
    """
    Counts unique vehicles per type in an observation window.

    Uses unique track_ids to avoid double-counting the same vehicle
    across multiple frames in the rolling window.

    Future: This module is complete and unlikely to need ML replacement.
            Counting is exact given correct tracking.
    """

    def count(self, tracked_objects: List[TrackedObject]) -> VehicleCounts:
        """
        Count unique vehicles by type.

        Args:
            tracked_objects: Flat list of ALL tracked objects across the window
                             (may contain the same track_id in multiple frames).

        Returns:
            VehicleCounts with per-type breakdown and distribution %.
        """
        if not tracked_objects:
            return VehicleCounts(confidence=0.99)

        # Deduplicate by track_id — use the most recent occurrence per track
        latest: dict[int, TrackedObject] = {}
        for obj in tracked_objects:
            latest[obj.track_id] = obj  # overwrite → last frame wins

        unique_vehicles = list(latest.values())

        type_counts: Counter = Counter(obj.vehicle_type for obj in unique_vehicles)

        cars       = type_counts.get(VehicleType.CAR,       0)
        bikes      = type_counts.get(VehicleType.BIKE,      0)
        buses      = type_counts.get(VehicleType.BUS,       0)
        trucks     = type_counts.get(VehicleType.TRUCK,     0)
        autos      = type_counts.get(VehicleType.AUTO,      0)
        emergency  = type_counts.get(VehicleType.EMERGENCY, 0)
        pedestrians= type_counts.get(VehicleType.PEDESTRIAN,0)
        total      = len(unique_vehicles)

        distribution: dict[str, float] = {}
        if total > 0:
            for vtype, count in type_counts.items():
                distribution[vtype.value] = round((count / total) * 100, 1)

        return VehicleCounts(
            cars=cars,
            bikes=bikes,
            buses=buses,
            trucks=trucks,
            autos=autos,
            emergency=emergency,
            pedestrians=pedestrians,
            total=total,
            distribution=distribution,
            confidence=0.99,
        )
