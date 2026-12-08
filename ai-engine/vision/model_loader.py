"""
UrbanPulse AI — Model Loader (Singleton)
=========================================
YOLO is loaded exactly once regardless of how many intersections/cameras
are active. All VisionPipeline instances share the same model object.

To swap models:  change model_path in VisionConfig.
Nothing else needs to change.
"""

from __future__ import annotations

import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_model(model_path: str, device: str) -> Any:
    """
    Load and cache a YOLO model. Called with the same arguments always
    returns the cached instance — YOLO is never loaded twice.

    Args:
        model_path: Path to .pt weights file. If not found, ultralytics
                    auto-downloads yolo11n.pt from the official registry.
        device:     "cpu" or "cuda"

    Returns:
        ultralytics.YOLO model instance ready for inference.
    """
    try:
        from ultralytics import YOLO
    except ImportError:
        logger.warning(
            "[ModelLoader] ultralytics not installed — all cameras will use SyntheticDetector. "
            "Run: pip install ultralytics"
        )
        return None

    # Ensure models directory exists
    model_file = Path(model_path)
    model_file.parent.mkdir(parents=True, exist_ok=True)

    logger.info(f"[ModelLoader] Loading YOLO from: {model_path} on {device}")

    try:
        model = YOLO(str(model_path))  # auto-downloads if not found
        model.to(device)
        logger.info(f"[ModelLoader] Model ready — {model_path}")
        return model
    except Exception as e:
        logger.warning(f"[ModelLoader] Failed to load model ({e}) — using SyntheticDetector")
        return None


class ModelLoader:
    """
    Thin wrapper around get_model() that stores config for convenience.
    Used by VisionPipeline and CameraManager.
    """

    def __init__(self, model_path: str = "datasets/models/yolo11n.pt", device: str = "cpu"):
        self.model_path = model_path
        self.device = device
        self._model = None

    def load(self) -> Any:
        """Load (or retrieve cached) model."""
        self._model = get_model(self.model_path, self.device)
        return self._model

    @property
    def model(self) -> Any:
        if self._model is None:
            self.load()
        return self._model
