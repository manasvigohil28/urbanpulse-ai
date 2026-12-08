"""
UrbanPulse AI — Shared Observation Schemas
==========================================
All Pydantic models and dataclasses used across Phase 2 (Vision Engine)
and Phase 3 (Traffic Understanding Engine).

These schemas are the contract between:
  - Vision Engine  → produces DetectionResult
  - Understanding  → consumes DetectionResult, produces ObservationResult
  - CityState      → aggregates all ObservationResults

Later, the FastAPI backend will import these schemas directly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple
import time


# ─────────────────────────────────────────────────────────────────────────────
# ENUMS
# ─────────────────────────────────────────────────────────────────────────────

class VehicleType(str, Enum):
    CAR       = "car"
    BIKE      = "bike"
    BUS       = "bus"
    TRUCK     = "truck"
    AUTO      = "auto"
    EMERGENCY = "emergency"
    PEDESTRIAN = "pedestrian"
    UNKNOWN   = "unknown"


class LOS(str, Enum):
    """Highway Capacity Manual Level of Service grades."""
    A = "A"   # Free flow — best
    B = "B"   # Reasonably free flow
    C = "C"   # Stable flow, some restriction
    D = "D"   # Approaching unstable — heavy
    E = "E"   # Unstable — at capacity
    F = "F"   # Forced / breakdown — worst


class QueueSeverity(str, Enum):
    LOW      = "LOW"
    MEDIUM   = "MEDIUM"
    HIGH     = "HIGH"
    CRITICAL = "CRITICAL"


class IncidentType(str, Enum):
    STOPPED_VEHICLE       = "Stopped Vehicle"
    HEAVY_CONGESTION      = "Heavy Congestion"
    WRONG_DIRECTION       = "Wrong Direction"
    ROAD_BLOCKAGE         = "Road Blockage"
    QUEUE_GROWING_RAPIDLY = "Queue Growing Rapidly"
    EMERGENCY_VEHICLE     = "Emergency Vehicle"


# ─────────────────────────────────────────────────────────────────────────────
# PHASE 2 — VISION ENGINE SCHEMAS
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class RawDetection:
    """
    Single bounding-box detection from YOLO before tracking is applied.
    One per detected object per frame.
    """
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_id: int
    vehicle_type: VehicleType
    center: Tuple[float, float]


@dataclass
class TrackedObject:
    """
    A detection enriched with a persistent ByteTrack ID and velocity vector.
    One per tracked vehicle per frame.
    This is the core unit consumed by the Traffic Understanding Engine.
    """
    track_id: int
    vehicle_type: VehicleType
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    center: Tuple[float, float]    # (cx, cy) in pixels
    velocity: Tuple[float, float]  # (vx, vy) pixels/frame
    timestamp: float               # seconds from video start

    @property
    def bbox_area(self) -> float:
        return max(0.0, (self.x2 - self.x1) * (self.y2 - self.y1))

    @property
    def speed_px_per_frame(self) -> float:
        vx, vy = self.velocity
        return (vx ** 2 + vy ** 2) ** 0.5


@dataclass
class ProcessingStats:
    """
    Timing breakdown per frame / per observation window.
    Powers the AI Health Panel on the dashboard.
    """
    inference_time_ms: float        # YOLO forward pass
    tracking_time_ms: float         # ByteTrack update
    understanding_time_ms: float    # All 7 understanding modules
    total_time_ms: float
    fps: float                      # 1000 / total_time_ms
    frames_processed: int = 0
    window_duration_s: float = 0.0


@dataclass
class DetectionResult:
    """
    Output of ONE frame processed through Phase 2 (YOLO + ByteTrack).
    This is what the Traffic Understanding Engine consumes.
    """
    frame_no: int
    timestamp: float                       # seconds from stream start
    tracked_objects: List[TrackedObject]
    processing_stats: ProcessingStats
    frame_width: int = 640
    frame_height: int = 480

    @property
    def vehicle_count(self) -> int:
        return len(self.tracked_objects)

    @property
    def frame_area(self) -> int:
        return self.frame_width * self.frame_height


# ─────────────────────────────────────────────────────────────────────────────
# PHASE 3 — UNDERSTANDING ENGINE MODULE OUTPUTS
# Each module returns its own typed result with a confidence score.
# Confidence is isolated here so future ML models can replace the heuristics.
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class VehicleCounts:
    cars: int = 0
    bikes: int = 0
    buses: int = 0
    trucks: int = 0
    autos: int = 0
    emergency: int = 0
    pedestrians: int = 0
    total: int = 0
    distribution: Dict[str, float] = field(default_factory=dict)  # type → %
    confidence: float = 0.99   # exact counting, very high confidence


@dataclass
class LaneStats:
    occupancy_percent: float                 # 0–100
    vehicles_per_lane: Dict[int, int]        # lane_id → count
    congestion_per_lane: Dict[int, bool]     # lane_id → is_congested
    road_utilization: float                  # 0–100 %
    confidence: float = 0.75


@dataclass
class SpeedStats:
    average_speed_kmh: float
    per_vehicle_speed: Dict[int, float]      # track_id → km/h
    traffic_flow_rate: float                 # vehicles per hour (estimated)
    confidence: float = 0.70


@dataclass
class QueueStats:
    queue_length: int                        # number of vehicles in queue
    queue_growth_rate: float                 # vehicles/second (+ growing, - shrinking)
    severity: QueueSeverity
    confidence: float = 0.68


@dataclass
class DensityStats:
    vehicle_density: float                   # vehicles/km² (estimated)
    lane_density: float                      # 0–100 % (normalized)
    road_occupancy: float                    # bbox area / frame area × 100
    congestion_percent: float                # 0–100
    confidence: float = 0.72


@dataclass
class LOSResult:
    grade: LOS
    score: float                             # numeric 0–100 (100 = best, A)
    confidence: float = 0.80


@dataclass
class IncidentReport:
    incidents: List[IncidentType] = field(default_factory=list)
    per_incident_confidence: Dict[str, float] = field(default_factory=dict)
    overall_confidence: float = 0.85


# ─────────────────────────────────────────────────────────────────────────────
# OBSERVATION RESULT — Final output per intersection per window
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class ObservationResult:
    """
    Complete traffic intelligence snapshot for one intersection over one
    observation window (default: 30 frames rolling).

    This is the output contract that the FastAPI backend's PredictionEngine
    will consume in Phase 4.
    """
    intersection: str
    timestamp: str                           # ISO-8601 wall-clock time
    vehicle_count: int
    cars: int
    bikes: int
    buses: int
    trucks: int
    average_speed: float                     # km/h
    queue_length: int                        # number of vehicles
    lane_density: float                      # 0–100 %
    los: str                                 # "A" through "F"
    incidents: List[str]
    confidence: float                        # weighted avg of all module confidences
    processing_time: str                     # "31ms"

    # Extended fields
    vehicle_distribution: Dict[str, float] = field(default_factory=dict)
    lane_stats: Optional[LaneStats] = None
    speed_stats: Optional[SpeedStats] = None
    queue_stats: Optional[QueueStats] = None
    density_stats: Optional[DensityStats] = None
    los_result: Optional[LOSResult] = None
    incident_report: Optional[IncidentReport] = None
    processing_stats: Optional[ProcessingStats] = None

    def to_dict(self) -> dict:
        return {
            "intersection": self.intersection,
            "timestamp": self.timestamp,
            "vehicle_count": self.vehicle_count,
            "cars": self.cars,
            "bikes": self.bikes,
            "buses": self.buses,
            "trucks": self.trucks,
            "average_speed": round(self.average_speed, 1),
            "queue_length": self.queue_length,
            "lane_density": round(self.lane_density, 1),
            "los": self.los,
            "incidents": self.incidents,
            "confidence": round(self.confidence, 2),
            "processing_time": self.processing_time,
        }


# ─────────────────────────────────────────────────────────────────────────────
# ROAD METADATA — Stored per intersection, used by downstream engines
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class RoadMetadata:
    road_type: str              # arterial / collector / highway / local
    speed_limit_kmh: float
    lane_width_m: float
    traffic_direction: str      # unidirectional / bidirectional
    zone_type: str              # commercial / residential / industrial / mixed
    camera_angle: float         # degrees from vertical
    signal_cycle_s: int = 90    # signal cycle duration in seconds


# ─────────────────────────────────────────────────────────────────────────────
# CITY STATE — True smart city aggregate across all intersections
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class IntersectionSnapshot:
    """One intersection's contribution to the CityState."""
    name: str
    observation: ObservationResult
    road_metadata: RoadMetadata


@dataclass
class CityState:
    """
    City-wide traffic intelligence snapshot.
    The Prediction Engine predicts the CITY, not one camera.
    The Optimization Engine optimizes the CITY, not one junction.

    {
      "timestamp": "2026-07-18T17:35:22Z",
      "city_health_score": 61.4,
      "total_vehicles": 612,
      "average_city_speed_kmh": 24.1,
      "critical_intersections": ["SG Highway Junction"],
      "intersections": [...]
    }
    """
    timestamp: str
    city_health_score: float                      # 0–100, weighted avg across intersections
    total_vehicles: int
    average_city_speed_kmh: float
    critical_intersections: List[str]             # names where LOS = E or F
    intersections: List[IntersectionSnapshot]
    processing_stats: Dict[str, ProcessingStats] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "city_health_score": round(self.city_health_score, 1),
            "total_vehicles": self.total_vehicles,
            "average_city_speed_kmh": round(self.average_city_speed_kmh, 1),
            "critical_intersections": self.critical_intersections,
            "intersections": [
                {
                    "name": snap.name,
                    "observation": snap.observation.to_dict(),
                }
                for snap in self.intersections
            ],
            "processing_stats": {
                name: {
                    "inference_time_ms": round(s.inference_time_ms, 1),
                    "tracking_time_ms": round(s.tracking_time_ms, 1),
                    "understanding_time_ms": round(s.understanding_time_ms, 1),
                    "total_time_ms": round(s.total_time_ms, 1),
                    "fps": round(s.fps, 1),
                }
                for name, s in self.processing_stats.items()
            },
        }
