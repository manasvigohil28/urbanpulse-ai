"""
UrbanPulse AI — Module 7: Incident Detector
=============================================
Input:  list[TrackedObject], LOSResult, QueueStats
Output: IncidentReport (list of incidents + per-incident confidence)

Rule-based v1. Four rules with clear isolation.
Confidence: 0.75 (varies per rule)

Rules:
  1. STOPPED_VEHICLE         — track stationary for N consecutive frames
  2. HEAVY_CONGESTION        — LOS = E or F
  3. WRONG_DIRECTION         — vehicle moving opposite to dominant flow
  4. ROAD_BLOCKAGE           — stopped vehicle + CRITICAL queue severity
  5. QUEUE_GROWING_RAPIDLY   — queue growth rate > threshold
  6. EMERGENCY_VEHICLE       — vehicle type = emergency

Architecture:
  Each rule is ONE private method.
  To replace a rule with an ML model:  override that method only.
  The evaluate() contract never changes.
"""

from __future__ import annotations

import math
from collections import defaultdict, deque
from typing import Dict, List, Tuple

from shared.schemas.observation import (
    IncidentReport, IncidentType, LOS, LOSResult, QueueSeverity,
    QueueStats, TrackedObject
)
from vision.config import IntersectionConfig


class IncidentDetector:
    """
    Rule-based incident detector.
    One IncidentDetector per intersection (maintains vehicle history state).

    Design principle:
      Each rule is isolated in its own method.
      Future AI models can replace individual methods without touching evaluate().
    """

    # Stopped vehicle: speed threshold and duration
    STOPPED_SPEED_PX       = 0.8    # pixels/frame
    STOPPED_FRAMES_MIN     = 25     # must be stopped for at least N frames

    # Wrong direction: negative Y velocity = moving up (opposite to typical traffic)
    WRONG_DIR_SPEED_PX     = 2.0    # minimum speed to count as wrong direction
    WRONG_DIR_FRAMES_MIN   = 10     # must persist for N frames

    # Queue growth alert threshold
    QUEUE_GROWTH_THRESHOLD = 1.5    # vehicles/second

    def __init__(self, intersection_config: IntersectionConfig):
        self._dominant_dir = intersection_config.dominant_direction
        self._traffic_dir = intersection_config.traffic_direction

        # track_id → deque of (vx, vy) history
        self._velocity_history: Dict[int, deque] = defaultdict(
            lambda: deque(maxlen=max(self.STOPPED_FRAMES_MIN, self.WRONG_DIR_FRAMES_MIN))
        )
        # track_id → deque of (cx, cy) history
        self._position_history: Dict[int, deque] = defaultdict(
            lambda: deque(maxlen=self.STOPPED_FRAMES_MIN)
        )

    def evaluate(
        self,
        tracked_objects: List[TrackedObject],
        los_result: LOSResult,
        queue_stats: QueueStats,
    ) -> IncidentReport:
        """
        Run all incident rules and return an IncidentReport.

        Args:
            tracked_objects:  Current frame's tracked vehicles
            los_result:       From LOSCalculator
            queue_stats:      From QueueEstimator

        Returns:
            IncidentReport with incidents list and per-incident confidence.
        """
        # Update track histories
        for obj in tracked_objects:
            self._velocity_history[obj.track_id].append(obj.velocity)
            self._position_history[obj.track_id].append(obj.center)

        incidents: Dict[IncidentType, float] = {}   # incident → confidence

        # ── Rule 1: Stopped Vehicle ───────────────────────────────────────────
        if self._rule_stopped_vehicle(tracked_objects):
            incidents[IncidentType.STOPPED_VEHICLE] = 0.80

        # ── Rule 2: Heavy Congestion (LOS E or F) ────────────────────────────
        if self._rule_heavy_congestion(los_result):
            incidents[IncidentType.HEAVY_CONGESTION] = 0.90

        # ── Rule 3: Wrong Direction ───────────────────────────────────────────
        if self._rule_wrong_direction(tracked_objects):
            incidents[IncidentType.WRONG_DIRECTION] = 0.72

        # ── Rule 4: Road Blockage (stopped + critical queue) ─────────────────
        if self._rule_road_blockage(tracked_objects, queue_stats):
            incidents[IncidentType.ROAD_BLOCKAGE] = 0.78

        # ── Rule 5: Queue Growing Rapidly ────────────────────────────────────
        if self._rule_queue_growing(queue_stats):
            incidents[IncidentType.QUEUE_GROWING_RAPIDLY] = 0.75

        # ── Rule 6: Emergency Vehicle ─────────────────────────────────────────
        from shared.schemas.observation import VehicleType
        if any(obj.vehicle_type == VehicleType.EMERGENCY for obj in tracked_objects):
            incidents[IncidentType.EMERGENCY_VEHICLE] = 0.95

        # Overall confidence = average of triggered incidents (or high if none)
        overall = (
            sum(incidents.values()) / len(incidents)
            if incidents else 0.92
        )

        return IncidentReport(
            incidents=list(incidents.keys()),
            per_incident_confidence={i.value: c for i, c in incidents.items()},
            overall_confidence=round(overall, 2),
        )

    # ──────────────────────────────────────────────────────────────────────────
    # Individual Rules (REPLACEMENT POINTS for future ML models)
    # ──────────────────────────────────────────────────────────────────────────

    def _rule_stopped_vehicle(self, tracked_objects: List[TrackedObject]) -> bool:
        """
        Rule v1: vehicle with near-zero speed for STOPPED_FRAMES_MIN consecutive frames.

        REPLACEMENT POINT: swap with CNN classifier trained on stopped vehicle images.
        """
        for obj in tracked_objects:
            history = list(self._velocity_history.get(obj.track_id, []))
            if len(history) < self.STOPPED_FRAMES_MIN:
                continue
            recent = history[-self.STOPPED_FRAMES_MIN:]
            all_stopped = all(
                math.sqrt(vx ** 2 + vy ** 2) < self.STOPPED_SPEED_PX
                for vx, vy in recent
            )
            if all_stopped:
                return True
        return False

    def _rule_heavy_congestion(self, los_result: LOSResult) -> bool:
        """
        Rule v1: LOS grade E or F.

        REPLACEMENT POINT: swap with ML congestion classifier using multi-modal inputs.
        """
        return los_result.grade in (LOS.E, LOS.F)

    def _rule_wrong_direction(self, tracked_objects: List[TrackedObject]) -> bool:
        """
        Rule v1: vehicle moving opposite to the legal flow for N frames.

        Only meaningful on a unidirectional road. On a bidirectional road both
        headings are legal, so roughly half of all vehicles move "against" any
        single reference axis and the rule fires on every frame — so skip it.

        Axis comes from dominant_direction:
          "north-south" → illegal motion is upward in frame   (vy < 0)
          "east-west"   → illegal motion is leftward in frame (vx < 0)

        REPLACEMENT POINT: use optical flow map + road graph to determine legal directions.
        """
        if self._traffic_dir != "unidirectional":
            return False

        east_west = "east" in (self._dominant_dir or "").lower()

        for obj in tracked_objects:
            history = list(self._velocity_history.get(obj.track_id, []))
            if len(history) < self.WRONG_DIR_FRAMES_MIN:
                continue
            recent = history[-self.WRONG_DIR_FRAMES_MIN:]

            # For dominant "north-south" or "east-west", check consistent movement
            consistent_wrong = sum(
                1 for vx, vy in recent
                if math.sqrt(vx ** 2 + vy ** 2) > self.WRONG_DIR_SPEED_PX
                and (vx if east_west else vy) < -self.WRONG_DIR_SPEED_PX
            )
            if consistent_wrong >= self.WRONG_DIR_FRAMES_MIN * 0.7:
                return True
        return False

    def _rule_road_blockage(
        self,
        tracked_objects: List[TrackedObject],
        queue_stats: QueueStats,
    ) -> bool:
        """
        Rule v1: stopped vehicle AND critical queue severity.

        REPLACEMENT POINT: use semantic segmentation to identify blocked lane areas.
        """
        has_stopped = self._rule_stopped_vehicle(tracked_objects)
        is_critical = queue_stats.severity == QueueSeverity.CRITICAL
        return has_stopped and is_critical

    def _rule_queue_growing(self, queue_stats: QueueStats) -> bool:
        """
        Rule v1: queue growth rate above threshold.

        REPLACEMENT POINT: predict queue growth using LSTM on queue history.
        """
        return queue_stats.queue_growth_rate > self.QUEUE_GROWTH_THRESHOLD
