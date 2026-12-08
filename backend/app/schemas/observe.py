# =============================================
# SCHEMAS: observe.py
# Observation Engine result contracts.
# ObservationResult defines exactly what YOLO must return in Phase 2.
# Shape is fixed — only engine internals change when YOLO is integrated.
# =============================================

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class ObservationResult(BaseModel):
    """
    ── AI ENGINE CONTRACT ──
    This is what the Observation Engine (future: YOLO + OpenCV) must produce
    for each camera. Current: populated with mock data.
    Phase 2: YOLO inference results map directly into these fields.

    Sub-responsibilities populating this contract:
      · Vehicle Detection   → vehicle_count, detected_objects
      · Queue Estimation    → queue_length_meters
      · Lane Density        → lane_density
      · Speed Estimation    → average_speed_kmh
      · Incident Detection  → anomaly_detected, anomaly_type
    """
    camera_id:           str
    vehicle_count:       int   = Field(..., ge=0)
    queue_length_meters: float = Field(..., ge=0.0)
    lane_density:        float = Field(..., ge=0.0, le=1.0,  description="0=empty, 1=gridlock")
    average_speed_kmh:   float = Field(..., ge=0.0)
    detected_objects:    List[str]                     # ["car", "truck", "motorcycle", ...]
    anomaly_detected:    bool
    anomaly_type:        Optional[str] = None
    anomaly_confidence:  float = Field(0.0, ge=0.0, le=1.0)
    confidence:          float = Field(..., ge=0.0, le=1.0)
    timestamp:           str


class CameraFeed(BaseModel):
    """Full camera metadata + live ObservationResult."""
    id:              str
    name:            str
    zone:            str
    subzone:         str
    status:          str              # online | offline | degraded
    ai_status:       str              # detecting | idle | offline
    lat:             float
    lng:             float
    resolution:      str
    fps:             int
    observation:     Optional[ObservationResult] = None


class CameraStats(BaseModel):
    """Aggregate statistics across the camera network."""
    total:     int
    online:    int
    offline:   int
    detecting: int
    anomalies: int


class ObserveResponse(BaseModel):
    """Full observe page payload."""
    feeds:      List[CameraFeed]
    stats:      CameraStats
    anomalies:  List[CameraFeed]    # Cameras with active anomalies
