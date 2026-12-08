"""
UrbanPulse AI — Camera Manager
================================
Orchestrates multiple VisionPipelines — one per intersection.

Design:
  - YOLO is loaded exactly ONCE via ModelLoader singleton
  - Each intersection gets its own VisionPipeline (independent tracking state)
  - Adding a new camera = one new entry in intersections.yaml, zero code change
  - CameraManager is the entry point for Phase 2 output

Usage:
    manager = CameraManager.from_yaml("config/intersections.yaml")
    result = manager.get_next_detection("SG Highway Junction")
    # → DetectionResult

    # Or iterate all intersections
    for name, pipeline in manager.pipelines.items():
        result = pipeline.process_next_frame()
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional

import yaml

from shared.schemas.observation import DetectionResult
from vision.config import IntersectionConfig, VisionConfig
from vision.model_loader import ModelLoader
from vision.pipeline import VisionPipeline

logger = logging.getLogger(__name__)


class CameraManager:
    """
    Manages all intersection cameras.

    CameraManager
        ↓
    Camera 1 (SG Highway)   → VisionPipeline → DetectionResult
    Camera 2 (Iskcon)       → VisionPipeline → DetectionResult
    Camera 3 (Nehru Bridge) → VisionPipeline → DetectionResult
    Camera 4 (Helmet Circle)→ VisionPipeline → DetectionResult
    """

    def __init__(
        self,
        intersection_configs: List[IntersectionConfig],
        vision_config: Optional[VisionConfig] = None,
    ):
        self._vision_config = vision_config or VisionConfig()
        self._configs       = intersection_configs

        # Load YOLO model exactly once — shared across all pipelines
        logger.info("[CameraManager] Loading YOLO model (once for all cameras)...")
        self._model_loader = ModelLoader(
            model_path=self._vision_config.model_path,
            device=self._vision_config.device,
        )
        model = self._model_loader.model  # triggers @lru_cache load

        # Create one VisionPipeline per intersection
        self._pipelines: Dict[str, VisionPipeline] = {}
        for cfg in intersection_configs:
            self._pipelines[cfg.name] = VisionPipeline(
                intersection_config=cfg,
                model=model,
                vision_config=self._vision_config,
            )

        synthetic_count = sum(
            1 for p in self._pipelines.values() if p.is_synthetic
        )
        logger.info(
            f"[CameraManager] Ready — {len(self._pipelines)} camera(s) "
            f"({synthetic_count} synthetic)"
        )

    # ──────────────────────────────────────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────────────────────────────────────

    def get_next_detection(self, intersection_name: str) -> Optional[DetectionResult]:
        """
        Process the next frame for a specific intersection.
        Returns DetectionResult or None if stream is exhausted.
        """
        pipeline = self._pipelines.get(intersection_name)
        if pipeline is None:
            logger.warning(f"[CameraManager] Unknown intersection: {intersection_name}")
            return None
        return pipeline.process_next_frame()

    def get_all_next_detections(self) -> Dict[str, Optional[DetectionResult]]:
        """
        Process the next frame for ALL intersections.
        Returns {intersection_name: DetectionResult | None}
        """
        return {
            name: pipeline.process_next_frame()
            for name, pipeline in self._pipelines.items()
        }

    @property
    def pipelines(self) -> Dict[str, VisionPipeline]:
        return self._pipelines

    @property
    def intersection_names(self) -> List[str]:
        return list(self._pipelines.keys())

    @property
    def configs(self) -> Dict[str, IntersectionConfig]:
        return {cfg.name: cfg for cfg in self._configs}

    def get_pipeline(self, name: str) -> Optional[VisionPipeline]:
        return self._pipelines.get(name)

    def release_all(self) -> None:
        """Release all VideoCapture handles."""
        for pipeline in self._pipelines.values():
            pipeline.release()
        logger.info("[CameraManager] All cameras released")

    # ──────────────────────────────────────────────────────────────────────────
    # Factory methods
    # ──────────────────────────────────────────────────────────────────────────

    @classmethod
    def from_yaml(
        cls,
        yaml_path: str = "config/intersections.yaml",
        vision_config: Optional[VisionConfig] = None,
    ) -> "CameraManager":
        """
        Build a CameraManager from intersections.yaml.
        This is the standard way to instantiate in production.
        """
        path = Path(yaml_path)
        if not path.exists():
            raise FileNotFoundError(f"intersections.yaml not found: {yaml_path}")

        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        # ai-engine/ root — relative source_path values are resolved against it
        engine_root = path.resolve().parent.parent

        def _resolve(src: str, src_type: str) -> str:
            if src_type != "file" or not src:
                return src
            p = Path(src)
            return str(p if p.is_absolute() else (engine_root / p))

        intersection_configs = []
        for item in data.get("intersections", []):
            cfg = IntersectionConfig(
                name             = item["name"],
                lat              = item.get("lat", 23.0225),
                lng              = item.get("lng", 72.5714),
                source_type      = item.get("source_type", "file"),
                source_path      = _resolve(item.get("source_path", ""),
                                            item.get("source_type", "file")),
                lane_count       = item.get("lane_count", 3),
                stop_line_y      = item.get("stop_line_y", 360),
                pixel_to_meter   = item.get("pixel_to_meter", 0.05),
                camera_angle     = item.get("camera_angle", 45.0),
                road_type        = item.get("road_type", "arterial"),
                speed_limit_kmh  = item.get("speed_limit_kmh", 60.0),
                lane_width_m     = item.get("lane_width_m", 3.5),
                traffic_direction= item.get("traffic_direction", "bidirectional"),
                zone_type        = item.get("zone_type", "commercial"),
                dominant_direction=item.get("dominant_direction", "north-south"),
                signal_cycle_s   = item.get("signal_cycle_s", 90),
            )
            intersection_configs.append(cfg)

        logger.info(f"[CameraManager] Loaded {len(intersection_configs)} intersections from {yaml_path}")
        return cls(intersection_configs, vision_config)

    @classmethod
    def from_single(
        cls,
        name: str,
        source_type: str,
        source_path: str,
        lane_count: int = 3,
        vision_config: Optional[VisionConfig] = None,
    ) -> "CameraManager":
        """
        Quick factory for a single camera — useful for CLI and testing.
        """
        cfg = IntersectionConfig(
            name=name,
            source_type=source_type,
            source_path=source_path,
            lane_count=lane_count,
        )
        return cls([cfg], vision_config)
