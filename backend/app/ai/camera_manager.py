import logging
from typing import Dict, Any, Optional
import sys
from pathlib import Path

# Ensure ai-engine is in path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "ai-engine"))

from vision.camera_manager import CameraManager as EngineCameraManager
from vision.config import VisionConfig

logger = logging.getLogger("CameraManager")

class AsyncCameraManager:
    """
    Backend integration layer for Camera Management.
    Handles stream discovery, reconnects, health, and frame fetching.
    """
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self._engine_manager = None
        self._camera_health = {}
        self._initialized = False

    async def initialize(self):
        logger.info("Initializing CameraManager...")
        vision_cfg = VisionConfig(
            model_path=self.config.get("model", "yolov10n.pt"),
            device=self.config.get("device", "cpu"),
            confidence_threshold=self.config.get("confidence_threshold", 0.25)
        )
        try:
            yaml_path = str(Path(__file__).parent.parent.parent.parent / "ai-engine/config/intersections.yaml")
            self._engine_manager = EngineCameraManager.from_yaml(yaml_path=yaml_path, vision_config=vision_cfg)
            for name in self._engine_manager.intersection_names:
                self._camera_health[name] = "ONLINE"
            self._initialized = True
            logger.info("Cameras initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize cameras: {e}")
            raise e

    def get_frames(self) -> Dict[str, Optional[Any]]:
        """Returns DetectionResult per camera."""
        if not self._initialized:
            return {}
        return self._engine_manager.get_all_next_detections()

    def get_camera_health(self) -> Dict[str, str]:
        return self._camera_health

    async def release_all(self):
        if self._engine_manager:
            self._engine_manager.release_all()
            self._initialized = False
