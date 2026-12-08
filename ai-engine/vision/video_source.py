"""
UrbanPulse AI — Video Source
==============================
Abstracts ALL video input behind a single interface.

Supported modes (switch via IntersectionConfig — zero code change):
  - "file"    → local .mp4 / .avi file
  - "webcam"  → USB/built-in webcam by index
  - "rtsp"    → RTSP CCTV stream URL

Synthetic fallback:
  If the requested source is unavailable, VideoSource automatically
  generates synthetic frames so the full pipeline can be tested
  without real video hardware.
"""

from __future__ import annotations

import logging
import random
from typing import Generator, Optional, Tuple

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# Source type constants — match intersections.yaml values
SOURCE_FILE     = "file"
SOURCE_WEBCAM   = "webcam"
SOURCE_RTSP     = "rtsp"
SOURCE_SYNTHETIC = "synthetic"


class VideoSource:
    """
    Unified video frame provider.

    Usage:
        source = VideoSource("file", "datasets/videos/sg_highway.mp4")
        for frame in source:
            # frame is np.ndarray (BGR, H×W×3)

    The rest of the engine never knows what the source type is.
    """

    def __init__(
        self,
        source_type: str,
        source_path: str,
        frame_width: int = 640,
        frame_height: int = 480,
    ):
        self.source_type  = source_type
        self.source_path  = source_path
        self.frame_width  = frame_width
        self.frame_height = frame_height

        self._cap: Optional[cv2.VideoCapture] = None
        self._synthetic    = False
        self._frame_no     = 0
        self._rng          = random.Random(42)  # deterministic synthetic data

        self._initialize()

    # ──────────────────────────────────────────────────────────────────────────
    # Initialization
    # ──────────────────────────────────────────────────────────────────────────

    def _initialize(self) -> None:
        if self.source_type == SOURCE_SYNTHETIC:
            self._activate_synthetic("Synthetic source requested explicitly")
            return

        if self.source_type == SOURCE_FILE:
            self._cap = cv2.VideoCapture(self.source_path)
            if not self._cap.isOpened():
                self._activate_synthetic(f"{self.source_path} not found")
                return

        elif self.source_type == SOURCE_WEBCAM:
            idx = int(self.source_path) if self.source_path.isdigit() else 0
            self._cap = cv2.VideoCapture(idx)
            if not self._cap.isOpened():
                self._activate_synthetic(f"Webcam {self.source_path} not available")
                return

        elif self.source_type == SOURCE_RTSP:
            self._cap = cv2.VideoCapture(self.source_path)
            if not self._cap.isOpened():
                self._activate_synthetic(f"RTSP stream unavailable: {self.source_path}")
                return

        else:
            self._activate_synthetic(f"Unknown source_type: {self.source_type}")
            return

        logger.info(f"[VideoSource] Opened {self.source_type}: {self.source_path}")

    def _activate_synthetic(self, reason: str) -> None:
        self._synthetic = True
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        logger.warning(f"[SYNTHETIC MODE] {reason} — generating synthetic frames")

    # ──────────────────────────────────────────────────────────────────────────
    # Frame Reading
    # ──────────────────────────────────────────────────────────────────────────

    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read the next frame.
        Returns (success, frame_bgr) or (False, None) when exhausted.
        """
        if self._synthetic:
            self._frame_no += 1
            return True, self._generate_synthetic_frame()

        ret, frame = self._cap.read()

        # Loop video files automatically
        if not ret and self.source_type == SOURCE_FILE:
            self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self._cap.read()

        if not ret or frame is None:
            return False, None

        self._frame_no += 1

        # Resize to target dimensions for consistent processing
        frame = cv2.resize(
            frame, (self.frame_width, self.frame_height),
            interpolation=cv2.INTER_LINEAR,
        )
        return True, frame

    # ──────────────────────────────────────────────────────────────────────────
    # Synthetic Frame Generation
    # ──────────────────────────────────────────────────────────────────────────

    def _generate_synthetic_frame(self) -> np.ndarray:
        """
        Generate a realistic-looking traffic scene frame for testing.
        All 7 understanding modules receive this and produce meaningful output.
        """
        w, h = self.frame_width, self.frame_height
        frame = np.zeros((h, w, 3), dtype=np.uint8)

        # Road background
        frame[:, :] = [50, 50, 50]

        # Lane markings (dashed white)
        num_lanes = 4
        for i in range(1, num_lanes):
            x = i * w // num_lanes
            for y in range(0, h, 40):
                cv2.line(frame, (x, y), (x, min(y + 20, h)), (200, 200, 200), 1)

        # Stop line
        stop_y = int(h * 0.75)
        cv2.line(frame, (0, stop_y), (w, stop_y), (255, 255, 255), 2)

        # Add some noise texture
        noise = np.random.randint(0, 15, (h, w, 3), dtype=np.uint8)
        frame = cv2.add(frame, noise)

        return frame

    # ──────────────────────────────────────────────────────────────────────────
    # Properties
    # ──────────────────────────────────────────────────────────────────────────

    @property
    def is_synthetic(self) -> bool:
        return self._synthetic

    @property
    def frame_count(self) -> int:
        return self._frame_no

    def get_fps(self) -> float:
        if self._cap is not None:
            fps = self._cap.get(cv2.CAP_PROP_FPS)
            if fps and fps > 0:
                return float(fps)
        return 30.0

    def get_dimensions(self) -> Tuple[int, int]:
        """Returns (width, height)."""
        return self.frame_width, self.frame_height

    def release(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    # ──────────────────────────────────────────────────────────────────────────
    # Iterator Interface
    # ──────────────────────────────────────────────────────────────────────────

    def __iter__(self) -> Generator[np.ndarray, None, None]:
        """Iterate frames. Loops video files. Stops on stream end."""
        while True:
            ok, frame = self.read_frame()
            if not ok:
                break
            yield frame

    def __repr__(self) -> str:
        mode = "SYNTHETIC" if self._synthetic else self.source_type.upper()
        return f"VideoSource({mode}: {self.source_path})"
