"""
UrbanPulse AI — Video Utilities
================================
Frame-level helpers for reading, resizing, and timestamping video frames.
Used by VideoSource and VisionPipeline.
"""

from __future__ import annotations

import cv2
import numpy as np
from typing import Tuple, Optional


def resize_frame(
    frame: np.ndarray,
    width: int = 640,
    height: int = 480,
    keep_aspect: bool = True,
) -> np.ndarray:
    """
    Resize a frame to target dimensions.
    If keep_aspect=True, pads with black bars instead of stretching.
    """
    if frame is None:
        return np.zeros((height, width, 3), dtype=np.uint8)

    h, w = frame.shape[:2]
    if h == height and w == width:
        return frame

    if not keep_aspect:
        return cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)

    # Letterbox resize
    scale = min(width / w, height / h)
    new_w = int(w * scale)
    new_h = int(h * scale)
    resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    x_off = (width - new_w) // 2
    y_off = (height - new_h) // 2
    canvas[y_off:y_off + new_h, x_off:x_off + new_w] = resized
    return canvas


def bgr_to_rgb(frame: np.ndarray) -> np.ndarray:
    """Convert OpenCV BGR frame to RGB (for display or ML models expecting RGB)."""
    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)


def safe_read_frame(cap: cv2.VideoCapture) -> Tuple[bool, Optional[np.ndarray]]:
    """
    Read a frame safely. Returns (True, frame) or (False, None).
    Handles None cap gracefully.
    """
    if cap is None:
        return False, None
    ret, frame = cap.read()
    if not ret or frame is None:
        return False, None
    return True, frame


def get_video_fps(cap: cv2.VideoCapture) -> float:
    """Get FPS from VideoCapture, defaulting to 30 if not available."""
    if cap is None:
        return 30.0
    fps = cap.get(cv2.CAP_PROP_FPS)
    return float(fps) if fps and fps > 0 else 30.0


def get_video_frame_count(cap: cv2.VideoCapture) -> int:
    """Get total frame count for video files."""
    if cap is None:
        return 0
    count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    return max(0, count)


def get_frame_dimensions(cap: cv2.VideoCapture) -> Tuple[int, int]:
    """Returns (width, height) of frames in this VideoCapture."""
    if cap is None:
        return 640, 480
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    return (w or 640, h or 480)


def draw_tracked_objects(frame: np.ndarray, tracked_objects: list) -> np.ndarray:
    """
    Draw bounding boxes and track IDs on a frame for debugging.
    tracked_objects: list of TrackedObject
    """
    COLOR_MAP = {
        "car":       (0, 255, 0),
        "bike":      (0, 200, 255),
        "bus":       (255, 100, 0),
        "truck":     (0, 0, 255),
        "auto":      (200, 200, 0),
        "emergency": (0, 0, 200),
        "unknown":   (128, 128, 128),
    }

    out = frame.copy()
    for obj in tracked_objects:
        x1, y1, x2, y2 = int(obj.x1), int(obj.y1), int(obj.x2), int(obj.y2)
        color = COLOR_MAP.get(obj.vehicle_type.value, (255, 255, 255))
        cv2.rectangle(out, (x1, y1), (x2, y2), color, 2)
        label = f"#{obj.track_id} {obj.vehicle_type.value}"
        cv2.putText(out, label, (x1, y1 - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1)
    return out
