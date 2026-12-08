"""
UrbanPulse AI — Vision Engine Configuration
============================================
All constants for the Vision Engine live here.
Nothing outside this file should have hardcoded values.

To switch from CPU to GPU:     device = "cuda"
To swap model:                 model_path = "datasets/models/yolo11s.pt"
To increase sensitivity:       confidence_threshold = 0.25
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class VisionConfig:
    """
    Global Vision Engine configuration.
    Loaded once. Shared across all cameras via ModelLoader singleton.
    """

    # ── Model ─────────────────────────────────────────────────────────────────
    model_path: str = "datasets/models/yolo11n.pt"
    device: str = "cpu"                      # "cuda" for GPU

    # ── YOLO Inference ────────────────────────────────────────────────────────
    confidence_threshold: float = 0.35
    iou_threshold: float = 0.45

    # YOLO inference resolution. 640 is the ultralytics default and misses
    # small/distant vehicles in wide junction shots; 1280 roughly doubles
    # recall on 1080p footage at ~3x the CPU cost.
    imgsz: int = 640

    # COCO class IDs for vehicles
    # 2=car  3=motorcycle  5=bus  7=truck
    vehicle_classes: List[int] = field(default_factory=lambda: [2, 3, 5, 7])

    class_name_map: Dict[int, str] = field(default_factory=lambda: {
        2: "car",
        3: "bike",
        5: "bus",
        7: "truck",
    })

    # ── ByteTrack ─────────────────────────────────────────────────────────────
    track_activation_threshold: float = 0.25
    lost_track_buffer: int = 30              # frames before a track is retired
    minimum_matching_threshold: float = 0.80
    minimum_consecutive_frames: int = 1
    frame_rate: int = 30                     # assumed FPS for tracker

    # ── Frame Processing ──────────────────────────────────────────────────────
    frame_width: int = 640
    frame_height: int = 480


@dataclass
class IntersectionConfig:
    """
    Per-intersection configuration loaded from intersections.yaml.
    Includes road metadata that downstream Prediction, Optimization,
    and Routing engines will use in Phase 4.
    """

    # ── Identity ──────────────────────────────────────────────────────────────
    name: str

    # ── Camera / Video Source ─────────────────────────────────────────────────
    source_type: str        # "file" | "webcam" | "rtsp"
    source_path: str        # file path, webcam index "0", or rtsp URL

    # ── Geo position (approximate, for the Digital Twin map) ─────────────────
    lat: float = 23.0225
    lng: float = 72.5714

    # ── Geometry ──────────────────────────────────────────────────────────────
    lane_count: int = 3
    stop_line_y: int = 360             # pixel y-coordinate of stop line
    pixel_to_meter: float = 0.05       # metres per pixel

    # ── Camera Setup ──────────────────────────────────────────────────────────
    camera_angle: float = 45.0         # degrees from vertical

    # ── Road Metadata (used by downstream engines) ────────────────────────────
    road_type: str = "arterial"                # arterial / collector / highway / local
    speed_limit_kmh: float = 60.0
    lane_width_m: float = 3.5
    traffic_direction: str = "bidirectional"  # unidirectional / bidirectional
    zone_type: str = "commercial"             # commercial / residential / industrial / mixed
    dominant_direction: str = "north-south"   # for wrong-direction detection
    signal_cycle_s: int = 90                  # signal cycle in seconds
