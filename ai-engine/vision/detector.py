"""
UrbanPulse AI — Detector
=========================
Runs YOLOv11 inference on a single frame and returns raw detections.

The Detector knows about YOLO internally.
Nothing outside this file does.

For synthetic sources, a SyntheticDetector is used instead,
generating realistic random bounding boxes so the full pipeline runs.
"""

from __future__ import annotations

import logging
import random
import time
from abc import ABC, abstractmethod
from typing import List, Tuple

import numpy as np

from shared.schemas.observation import RawDetection, VehicleType
from vision.config import VisionConfig

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# BASE INTERFACE
# ─────────────────────────────────────────────────────────────────────────────

class BaseDetector(ABC):
    """
    Abstract detector interface.
    Detector and SyntheticDetector are both valid implementations.
    VisionPipeline uses this interface — it never knows which one is active.
    """

    @abstractmethod
    def detect(self, frame: np.ndarray) -> Tuple[List[RawDetection], float]:
        """
        Run detection on a frame.
        Returns (detections, inference_time_ms).
        """
        ...

    def _map_class_id(self, class_id: int, config: VisionConfig) -> VehicleType:
        """Map a COCO class ID to our VehicleType enum."""
        name = config.class_name_map.get(class_id, "unknown")
        try:
            return VehicleType(name)
        except ValueError:
            return VehicleType.UNKNOWN


# ─────────────────────────────────────────────────────────────────────────────
# REAL YOLO DETECTOR
# ─────────────────────────────────────────────────────────────────────────────

class Detector(BaseDetector):
    """
    YOLOv11 detector.
    Accepts a pre-loaded YOLO model from ModelLoader (never loads it itself).
    Returns RawDetection objects — no track IDs yet.
    """

    def __init__(self, model, config: VisionConfig):
        """
        Args:
            model:  Loaded ultralytics.YOLO instance from ModelLoader.
            config: VisionConfig with inference parameters.
        """
        self._model  = model
        self._config = config
        logger.debug(f"[Detector] Ready (conf={config.confidence_threshold}, iou={config.iou_threshold})")

    def detect(self, frame: np.ndarray) -> Tuple[List[RawDetection], float]:
        """
        Run YOLO inference on one frame.

        Returns:
            detections:       List of RawDetection (bbox, class, confidence)
            inference_ms:     Wall-clock time for this inference call
        """
        t0 = time.perf_counter()

        results = self._model(
            frame,
            conf=self._config.confidence_threshold,
            iou=self._config.iou_threshold,
            classes=self._config.vehicle_classes,
            imgsz=self._config.imgsz,
            verbose=False,
        )

        inference_ms = (time.perf_counter() - t0) * 1000.0
        detections: List[RawDetection] = []

        if not results or results[0].boxes is None:
            return detections, inference_ms

        boxes = results[0].boxes
        for box in boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            conf     = float(box.conf[0])
            class_id = int(box.cls[0])
            vtype    = self._map_class_id(class_id, self._config)
            cx       = (x1 + x2) / 2.0
            cy       = (y1 + y2) / 2.0

            detections.append(RawDetection(
                x1=float(x1), y1=float(y1),
                x2=float(x2), y2=float(y2),
                confidence=conf,
                class_id=class_id,
                vehicle_type=vtype,
                center=(cx, cy),
            ))

        return detections, inference_ms


# ─────────────────────────────────────────────────────────────────────────────
# SYNTHETIC DETECTOR
# ─────────────────────────────────────────────────────────────────────────────

class SyntheticDetector(BaseDetector):
    """
    Generates realistic random detections for testing without real video.

    Produces:
    - 5–20 vehicles per frame
    - Realistic size variation per vehicle type
    - Gentle positional drift across frames (simulates movement)
    - Stable class distribution (60% car, 20% bike, 10% bus, 10% truck)
    """

    # (vehicle_type, class_id, relative_box_size)
    _VEHICLE_POOL = [
        (VehicleType.CAR,   2, (0.10, 0.08)),   # 60% weight → 6 entries
        (VehicleType.CAR,   2, (0.10, 0.08)),
        (VehicleType.CAR,   2, (0.10, 0.08)),
        (VehicleType.CAR,   2, (0.10, 0.08)),
        (VehicleType.CAR,   2, (0.10, 0.08)),
        (VehicleType.CAR,   2, (0.10, 0.08)),
        (VehicleType.BIKE,  3, (0.05, 0.06)),   # 20% weight → 2 entries
        (VehicleType.BIKE,  3, (0.05, 0.06)),
        (VehicleType.BUS,   5, (0.18, 0.14)),   # 10% weight → 1 entry
        (VehicleType.TRUCK, 7, (0.15, 0.12)),   # 10% weight → 1 entry
    ]

    def __init__(self, frame_width: int = 640, frame_height: int = 480, seed: int = 0):
        self._w   = frame_width
        self._h   = frame_height
        self._rng = random.Random(seed)
        self._frame_no = 0

        # Persistent "vehicle" positions that drift across frames
        self._vehicles = self._spawn_vehicles(self._rng.randint(8, 16))

    def _spawn_vehicles(self, count: int) -> list:
        """Create initial synthetic vehicle positions."""
        vehicles = []
        for _ in range(count):
            vtype, cls_id, (rel_w, rel_h) = self._rng.choice(self._VEHICLE_POOL)
            cx = self._rng.uniform(0.05, 0.95) * self._w
            cy = self._rng.uniform(0.05, 0.95) * self._h
            bw = rel_w * self._w * self._rng.uniform(0.8, 1.2)
            bh = rel_h * self._h * self._rng.uniform(0.8, 1.2)
            speed_y = self._rng.uniform(1.0, 4.0)  # pixels per frame downward
            speed_x = self._rng.uniform(-0.5, 0.5)
            vehicles.append({
                "cx": cx, "cy": cy,
                "bw": bw, "bh": bh,
                "speed_x": speed_x, "speed_y": speed_y,
                "vtype": vtype, "cls_id": cls_id,
            })
        return vehicles

    def detect(self, frame: np.ndarray) -> Tuple[List[RawDetection], float]:
        t0 = time.perf_counter()
        self._frame_no += 1

        detections: List[RawDetection] = []
        active = []

        for v in self._vehicles:
            # Update position
            v["cx"] = (v["cx"] + v["speed_x"]) % self._w
            v["cy"] = (v["cy"] + v["speed_y"]) % self._h

            cx, cy = v["cx"], v["cy"]
            bw, bh = v["bw"], v["bh"]

            x1 = max(0.0, cx - bw / 2)
            y1 = max(0.0, cy - bh / 2)
            x2 = min(float(self._w), cx + bw / 2)
            y2 = min(float(self._h), cy + bh / 2)

            conf = self._rng.uniform(0.55, 0.98)

            detections.append(RawDetection(
                x1=x1, y1=y1, x2=x2, y2=y2,
                confidence=conf,
                class_id=v["cls_id"],
                vehicle_type=v["vtype"],
                center=(cx, cy),
            ))
            active.append(v)

        # Occasionally add/remove vehicles
        if self._rng.random() < 0.05:
            active.extend(self._spawn_vehicles(1))
        if len(active) > 20 and self._rng.random() < 0.05:
            active.pop(0)

        self._vehicles = active

        inference_ms = (time.perf_counter() - t0) * 1000.0
        return detections, inference_ms
