"""
UrbanPulse AI — ByteTrack Tracker
===================================
Assigns persistent track IDs to raw detections using ByteTrack
(via the `supervision` library).

The Tracker knows about ByteTrack internally.
Nothing outside this file does.

Design:
  - One Tracker instance per intersection (each has its own tracking state)
  - All intersections share the same YOLO model (via ModelLoader)
  - Velocity vectors are computed from consecutive frame positions
"""

from __future__ import annotations

import logging
import time
from typing import Dict, List, Optional, Tuple

import numpy as np

from shared.schemas.observation import RawDetection, TrackedObject, VehicleType
from vision.config import VisionConfig

logger = logging.getLogger(__name__)


class Tracker:
    """
    ByteTrack wrapper that converts RawDetection lists into
    TrackedObject lists with persistent IDs and velocity vectors.

    Velocity is computed as displacement between consecutive frames
    for each track_id. This feeds directly into SpeedEstimator.
    """

    def __init__(self, config: VisionConfig):
        self._config = config
        self._tracker = self._build_tracker()
        # track_id → last frame center (cx, cy)
        self._prev_centers: Dict[int, Tuple[float, float]] = {}
        logger.debug("[Tracker] ByteTrack initialized")

    def _build_tracker(self):
        """
        Build supervision ByteTrack tracker.
        Isolated here so it can be swapped for a different tracker later.

        supervision 0.29 uses sv.ByteTrack (sv.ByteTracker was renamed).
        The deprecation warning is suppressed — we'll migrate to sv.Trackers in Phase 4.
        """
        try:
            import warnings
            import supervision as sv

            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tracker = sv.ByteTrack(
                    track_activation_threshold=self._config.track_activation_threshold,
                    lost_track_buffer=self._config.lost_track_buffer,
                    minimum_matching_threshold=self._config.minimum_matching_threshold,
                    minimum_consecutive_frames=self._config.minimum_consecutive_frames,
                    frame_rate=self._config.frame_rate,
                )
            logger.debug("[Tracker] ByteTrack (supervision) initialized")
            return tracker
        except Exception as e:
            logger.warning(f"[Tracker] ByteTrack init failed ({e}), using FallbackTracker")
            return _FallbackTracker()

    def update(
        self,
        detections: List[RawDetection],
        frame_timestamp: float,
    ) -> Tuple[List[TrackedObject], float]:
        """
        Update tracker with new detections from one frame.

        Args:
            detections:       Raw YOLO detections for this frame
            frame_timestamp:  Seconds from stream start

        Returns:
            (tracked_objects, tracking_time_ms)
        """
        t0 = time.perf_counter()

        if not detections:
            tracking_ms = (time.perf_counter() - t0) * 1000.0
            return [], tracking_ms

        # Build supervision Detections object
        import supervision as sv

        xyxy       = np.array([[d.x1, d.y1, d.x2, d.y2] for d in detections], dtype=np.float32)
        confidence = np.array([d.confidence for d in detections], dtype=np.float32)
        class_ids  = np.array([d.class_id   for d in detections], dtype=int)

        sv_dets = sv.Detections(
            xyxy=xyxy,
            confidence=confidence,
            class_id=class_ids,
        )

        # Update ByteTrack — returns Detections with tracker_id populated
        tracks = self._tracker.update_with_detections(sv_dets)

        tracked_objects: List[TrackedObject] = []

        if tracks is None or len(tracks) == 0:
            tracking_ms = (time.perf_counter() - t0) * 1000.0
            return tracked_objects, tracking_ms

        for i in range(len(tracks.xyxy)):
            tid = None
            if tracks.tracker_id is not None and i < len(tracks.tracker_id):
                tid = tracks.tracker_id[i]
            if tid is None:
                continue

            track_id = int(tid)
            x1, y1, x2, y2 = tracks.xyxy[i].tolist()
            cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            conf    = float(tracks.confidence[i]) if tracks.confidence is not None else 0.5
            cls_id  = int(tracks.class_id[i])     if tracks.class_id  is not None else 2

            vtype = self._map_class(cls_id)

            # Velocity from frame-to-frame displacement
            prev = self._prev_centers.get(track_id)
            vx, vy = (cx - prev[0], cy - prev[1]) if prev else (0.0, 0.0)
            self._prev_centers[track_id] = (cx, cy)

            tracked_objects.append(TrackedObject(
                track_id=track_id,
                vehicle_type=vtype,
                x1=float(x1), y1=float(y1),
                x2=float(x2), y2=float(y2),
                confidence=conf,
                center=(cx, cy),
                velocity=(vx, vy),
                timestamp=frame_timestamp,
            ))

        tracking_ms = (time.perf_counter() - t0) * 1000.0
        return tracked_objects, tracking_ms

    def _map_class(self, class_id: int) -> VehicleType:
        name = self._config.class_name_map.get(class_id, "unknown")
        try:
            return VehicleType(name)
        except ValueError:
            return VehicleType.UNKNOWN

    def reset(self) -> None:
        """Reset tracking state (call when video loops or stream reconnects)."""
        self._tracker = self._build_tracker()
        self._prev_centers.clear()


# ─────────────────────────────────────────────────────────────────────────────
# FALLBACK TRACKER (if supervision fails)
# ─────────────────────────────────────────────────────────────────────────────

class _FallbackTracker:
    """
    Simple nearest-neighbor tracker used when supervision is unavailable.
    Assigns sequential IDs. Not production-quality but keeps the pipeline running.
    """

    def __init__(self):
        self._next_id = 1

    def update_with_detections(self, sv_dets):
        """Attach sequential IDs to every detection."""
        import supervision as sv
        n = len(sv_dets.xyxy)
        ids = np.array([self._next_id + i for i in range(n)], dtype=int)
        self._next_id += n

        # Return a Detections-like object with tracker_id set
        result = sv.Detections(
            xyxy=sv_dets.xyxy,
            confidence=sv_dets.confidence,
            class_id=sv_dets.class_id,
        )
        result.tracker_id = ids
        return result
