"""
UrbanPulse AI — Observation Engine
=====================================
Orchestrates the complete Phase 3 pipeline for ONE intersection.

Pipeline:
    DetectionResult (per frame, from VisionPipeline)
        ↓  push_frame()
    Rolling Window (deque of N frames)
        ↓  on every new frame after warmup
    VehicleCounter → VehicleCounts
    LaneEstimator  → LaneStats
    SpeedEstimator → SpeedStats
    QueueEstimator → QueueStats
    DensityEstimator → DensityStats
    LOSCalculator  → LOSResult
    IncidentDetector → IncidentReport
        ↓
    ObservationResult

Rolling window behavior:
  - Frames 1–29: warming up, push_frame() returns None
  - Frame 30:    first ObservationResult emitted
  - Frame 31:    window slides → new result (frames 2–31)
  - Frame N:     continuous, low-latency analytics

This is production-grade, not batch-based.
"""

from __future__ import annotations

import datetime
import logging
import time
from collections import deque
from typing import List, Optional

from shared.schemas.observation import (
    DetectionResult, ObservationResult, ProcessingStats, TrackedObject
)
from shared.utils.math_utils import compute_weighted_confidence
from understanding.density_estimator import DensityEstimator
from understanding.incident_detector import IncidentDetector
from understanding.lane_estimator import LaneEstimator
from understanding.los_calculator import LOSCalculator
from understanding.queue_estimator import QueueEstimator
from understanding.speed_estimator import SpeedEstimator
from understanding.vehicle_counter import VehicleCounter
from vision.config import IntersectionConfig

logger = logging.getLogger(__name__)


class ObservationEngine:
    """
    Phase 3 orchestrator for a single intersection.

    One ObservationEngine per intersection.
    Maintains rolling window of DetectionResults and runs all 7 modules.
    """

    def __init__(
        self,
        intersection_config: IntersectionConfig,
        window_size: int = 30,
        fps: float = 30.0,
    ):
        self._cfg         = intersection_config
        self._window_size = window_size
        self._fps         = fps

        # Rolling window — the core of continuous analytics
        self._window: deque[DetectionResult] = deque(maxlen=window_size)

        # ── Understanding modules ─────────────────────────────────────────────
        self._counter   = VehicleCounter()
        self._lanes     = LaneEstimator(intersection_config)
        self._speed     = SpeedEstimator(intersection_config, fps=fps)
        self._queue     = QueueEstimator(intersection_config, fps=fps)
        self._density   = DensityEstimator(intersection_config)
        self._los       = LOSCalculator(intersection_config)
        self._incidents = IncidentDetector(intersection_config)

        self._obs_count = 0
        logger.info(
            f"[ObservationEngine] Ready: {intersection_config.name} "
            f"| window={window_size} frames | fps={fps}"
        )

    def push_frame(self, detection: DetectionResult) -> Optional[ObservationResult]:
        """
        Push one DetectionResult into the rolling window.

        Returns:
            ObservationResult if window is full (warmed up), else None.
        """
        self._window.append(detection)

        if len(self._window) < self._window_size:
            # Still warming up
            return None

        return self._compute_observation()

    def observe_now(self) -> Optional[ObservationResult]:
        """
        Force an observation even if window isn't full.
        Useful for one-shot testing with fewer frames.
        """
        if not self._window:
            return None
        return self._compute_observation()

    # ──────────────────────────────────────────────────────────────────────────
    # Core Computation
    # ──────────────────────────────────────────────────────────────────────────

    def _compute_observation(self) -> ObservationResult:
        """
        Run all 7 understanding modules on the current window.
        """
        t_understanding_start = time.perf_counter()
        self._obs_count += 1

        frames  = list(self._window)
        latest  = frames[-1]

        frame_w = latest.frame_width
        frame_h = latest.frame_height

        # ── Flat list of all objects across the entire window (for counters) ──
        all_objects: List[TrackedObject] = [
            obj for dr in frames for obj in dr.tracked_objects
        ]

        # ── Latest frame objects only (for per-frame modules) ─────────────────
        latest_objects: List[TrackedObject] = latest.tracked_objects

        # ── Module 1: Vehicle Counter (uses deduplicated window objects) ───────
        counts = self._counter.count(all_objects)

        # ── Module 2: Lane Estimator (latest frame — current spatial distribution)
        lane_stats = self._lanes.estimate(latest_objects, frame_w, frame_h)

        # ── Module 3: Speed Estimator (latest frame — current velocities) ─────
        speed_stats = self._speed.estimate(latest_objects)

        # ── Module 4: Queue Estimator (latest frame — current queue state) ────
        queue_stats = self._queue.estimate(latest_objects)

        # ── Module 5: Density Estimator ────────────────────────────────────────
        density_stats = self._density.estimate(
            counts, lane_stats, latest_objects, frame_w, frame_h
        )

        # ── Module 6: LOS Calculator ───────────────────────────────────────────
        los_result = self._los.calculate(speed_stats, density_stats)

        # ── Module 7: Incident Detector ────────────────────────────────────────
        incident_report = self._incidents.evaluate(
            latest_objects, los_result, queue_stats
        )

        understanding_ms = (time.perf_counter() - t_understanding_start) * 1000.0

        # ── Aggregate ProcessingStats across window ────────────────────────────
        total_inference_ms  = sum(f.processing_stats.inference_time_ms  for f in frames)
        total_tracking_ms   = sum(f.processing_stats.tracking_time_ms   for f in frames)
        avg_inference_ms    = total_inference_ms  / len(frames)
        avg_tracking_ms     = total_tracking_ms   / len(frames)
        total_time_ms       = avg_inference_ms + avg_tracking_ms + understanding_ms
        fps_estimate        = 1000.0 / total_time_ms if total_time_ms > 0 else 0.0

        agg_stats = ProcessingStats(
            inference_time_ms=round(avg_inference_ms, 1),
            tracking_time_ms=round(avg_tracking_ms, 1),
            understanding_time_ms=round(understanding_ms, 1),
            total_time_ms=round(total_time_ms, 1),
            fps=round(fps_estimate, 1),
            frames_processed=len(frames),
            window_duration_s=round(len(frames) / self._fps, 2),
        )

        # ── Weighted confidence: all module confidences ─────────────────────────
        confidences = [
            counts.confidence,
            lane_stats.confidence,
            speed_stats.confidence,
            queue_stats.confidence,
            density_stats.confidence,
            los_result.confidence,
            incident_report.overall_confidence,
        ]
        # Weights: higher for more reliable modules
        weights = [0.99, 0.72, 0.68, 0.65, 0.70, 0.82, 0.75]
        overall_confidence = compute_weighted_confidence(confidences, weights)

        # ── Incidents list ───────────────────────────────────────────────────────
        incident_list = [i.value for i in incident_report.incidents]

        # ── Assemble ObservationResult ───────────────────────────────────────────
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

        result = ObservationResult(
            intersection=self._cfg.name,
            timestamp=timestamp,
            vehicle_count=counts.total,
            cars=counts.cars,
            bikes=counts.bikes,
            buses=counts.buses,
            trucks=counts.trucks,
            average_speed=speed_stats.average_speed_kmh,
            queue_length=queue_stats.queue_length,
            lane_density=density_stats.lane_density,
            los=los_result.grade.value,
            incidents=incident_list,
            confidence=round(overall_confidence, 2),
            processing_time=f"{round(total_time_ms)}ms",
            vehicle_distribution=counts.distribution,
            lane_stats=lane_stats,
            speed_stats=speed_stats,
            queue_stats=queue_stats,
            density_stats=density_stats,
            los_result=los_result,
            incident_report=incident_report,
            processing_stats=agg_stats,
        )

        logger.debug(
            f"[{self._cfg.name}] obs#{self._obs_count} | "
            f"vehicles={counts.total} | LOS={los_result.grade.value} | "
            f"speed={speed_stats.average_speed_kmh:.1f}km/h | "
            f"queue={queue_stats.queue_length} | "
            f"{round(total_time_ms)}ms"
        )

        return result

    @property
    def window_size(self) -> int:
        return self._window_size

    @property
    def frames_collected(self) -> int:
        return len(self._window)

    @property
    def is_warmed_up(self) -> bool:
        return len(self._window) >= self._window_size
