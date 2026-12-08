"""
UrbanPulse AI — Vision Pipeline
=================================
Orchestrates the Phase 2 pipeline for ONE intersection:

  VideoSource → Detector → Tracker → DetectionResult

Public API:
    pipeline = VisionPipeline(intersection_config, model)
    result: DetectionResult = pipeline.process_next_frame()

The pipeline exposes exactly one method: process_next_frame().
Nothing outside this file knows about YOLO, ByteTrack, or VideoSource.
"""

from __future__ import annotations

import logging
import time
from typing import Optional

import numpy as np

from shared.schemas.observation import DetectionResult, ProcessingStats
from vision.config import IntersectionConfig, VisionConfig
from vision.detector import BaseDetector, Detector, SyntheticDetector
from vision.model_loader import ModelLoader
from vision.tracker import Tracker
from vision.video_source import VideoSource

logger = logging.getLogger(__name__)


class VisionPipeline:
    """
    Phase 2 Vision Pipeline for a single camera / intersection.

    One VisionPipeline per intersection.
    All pipelines share the same YOLO model via ModelLoader singleton.
    Each pipeline has its OWN VideoSource and Tracker (independent state).
    """

    def __init__(
        self,
        intersection_config: IntersectionConfig,
        model=None,
        vision_config: Optional[VisionConfig] = None,
    ):
        self._cfg  = intersection_config
        self._vcfg = vision_config or VisionConfig()

        # ── Video Source ─────────────────────────────────────────────────────
        self._source = VideoSource(
            source_type=intersection_config.source_type,
            source_path=intersection_config.source_path,
            frame_width=self._vcfg.frame_width,
            frame_height=self._vcfg.frame_height,
        )

        # ── Detector (real or synthetic) ─────────────────────────────────────
        if self._source.is_synthetic or model is None:
            self._detector: BaseDetector = SyntheticDetector(
                frame_width=self._vcfg.frame_width,
                frame_height=self._vcfg.frame_height,
                seed=hash(intersection_config.name) % 10000,
            )
            logger.info(f"[{intersection_config.name}] Using SyntheticDetector")
        else:
            self._detector = Detector(model, self._vcfg)
            logger.info(f"[{intersection_config.name}] Using YOLO Detector")

        # ── Tracker (one per intersection — independent ByteTrack state) ─────
        self._tracker = Tracker(self._vcfg)

        # ── State ────────────────────────────────────────────────────────────
        self._frame_no   = 0
        self._start_time = time.time()
        self._fps        = self._source.get_fps()

        logger.info(
            f"[VisionPipeline] Ready: {intersection_config.name} | "
            f"source={self._source!r} | fps={self._fps}"
        )

    def process_next_frame(self) -> Optional[DetectionResult]:
        """
        Read one frame, run YOLO, run ByteTrack, return DetectionResult.
        Returns None when the video source is exhausted (non-looping streams).
        """
        total_t0 = time.perf_counter()

        # 1. Read frame
        ok, frame = self._source.read_frame()
        if not ok:
            return None

        self._frame_no += 1
        timestamp = self._frame_no / self._fps

        # 2. Detect
        raw_detections, inference_ms = self._detector.detect(frame)

        # 3. Track
        tracked_objects, tracking_ms = self._tracker.update(raw_detections, timestamp)

        total_ms = (time.perf_counter() - total_t0) * 1000.0

        stats = ProcessingStats(
            inference_time_ms=inference_ms,
            tracking_time_ms=tracking_ms,
            understanding_time_ms=0.0,   # filled in by ObservationEngine
            total_time_ms=total_ms,
            fps=1000.0 / total_ms if total_ms > 0 else 0.0,
            frames_processed=self._frame_no,
        )

        w, h = self._source.get_dimensions()

        return DetectionResult(
            frame_no=self._frame_no,
            timestamp=timestamp,
            tracked_objects=tracked_objects,
            processing_stats=stats,
            frame_width=w,
            frame_height=h,
        )

    @property
    def source(self) -> VideoSource:
        """The underlying VideoSource — lets callers read a frame themselves
        and pass it to process_frame(), e.g. to annotate it afterwards."""
        return self._source

    def process_frame(self, frame: np.ndarray) -> Optional[DetectionResult]:
        """
        Process an externally provided frame (skips VideoSource).
        Useful for integration testing and backend injection.
        """
        total_t0 = time.perf_counter()
        self._frame_no += 1
        timestamp = self._frame_no / self._fps

        raw_detections, inference_ms = self._detector.detect(frame)
        tracked_objects, tracking_ms = self._tracker.update(raw_detections, timestamp)

        total_ms = (time.perf_counter() - total_t0) * 1000.0

        h, w = frame.shape[:2]

        return DetectionResult(
            frame_no=self._frame_no,
            timestamp=timestamp,
            tracked_objects=tracked_objects,
            processing_stats=ProcessingStats(
                inference_time_ms=inference_ms,
                tracking_time_ms=tracking_ms,
                understanding_time_ms=0.0,
                total_time_ms=total_ms,
                fps=1000.0 / total_ms if total_ms > 0 else 0.0,
                frames_processed=self._frame_no,
            ),
            frame_width=w,
            frame_height=h,
        )

    @property
    def intersection_name(self) -> str:
        return self._cfg.name

    @property
    def is_synthetic(self) -> bool:
        return self._source.is_synthetic

    def release(self) -> None:
        self._source.release()
