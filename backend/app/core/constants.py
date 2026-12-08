# =============================================
# CORE: constants.py
# City-wide domain constants shared across all engines.
# Never use magic strings in service code — import from here.
# =============================================

from enum import Enum


# ── City Geography ────────────────────────────────────────────────────────────

CITY_NAME = "Mumbai"
CITY_TIMEZONE = "Asia/Kolkata"

ZONES = [
    "Zone 1 — South",
    "Zone 2 — North",
    "Zone 3 — Central East",
    "Zone 4 — West",
    "Zone 5 — Eastern Suburbs",
]

# ── Level of Service (LOS) ────────────────────────────────────────────────────
# Based on HCM (Highway Capacity Manual) definitions

LOS_GRADES = {
    "A": "Free Flow",
    "B": "Stable Flow",
    "C": "Approaching Unstable",
    "D": "Near Capacity",
    "E": "At Capacity",
    "F": "Breakdown / Gridlock",
}

LOS_COLORS = {
    "A": "#10B981",   # emerald-500
    "B": "#34D399",   # emerald-400
    "C": "#FBBF24",   # amber-400
    "D": "#F97316",   # orange-500
    "E": "#EF4444",   # red-500
    "F": "#7F1D1D",   # red-900
}


# ── Alert Severities ──────────────────────────────────────────────────────────

class AlertSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH     = "high"
    MEDIUM   = "medium"
    LOW      = "low"


class AlertType(str, Enum):
    CONGESTION  = "congestion"
    INCIDENT    = "incident"
    EMISSION    = "emission"
    SIGNAL      = "signal"
    PREDICTION  = "prediction"
    SYSTEM      = "system"


class AlertStatus(str, Enum):
    UNREAD      = "unread"
    READ        = "read"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in-progress"
    RESOLVED    = "resolved"


# ── Camera / Vision ───────────────────────────────────────────────────────────

class CameraStatus(str, Enum):
    ONLINE   = "online"
    OFFLINE  = "offline"
    DEGRADED = "degraded"


class AIStatus(str, Enum):
    DETECTING = "detecting"
    IDLE      = "idle"
    OFFLINE   = "offline"
    ERROR     = "error"


class AnomalyType(str, Enum):
    STATIONARY_VEHICLE = "stationary-vehicle"
    WRONG_WAY_DRIVER   = "wrong-way-driver"
    OVERCROWDING       = "overcrowding"
    DEBRIS             = "debris"
    PEDESTRIAN_SPILL   = "pedestrian-spill"


ANOMALY_METADATA = {
    AnomalyType.STATIONARY_VEHICLE: {"label": "Stationary Vehicle",  "color": "#F97316", "severity": AlertSeverity.HIGH},
    AnomalyType.WRONG_WAY_DRIVER:   {"label": "Wrong-Way Driver",    "color": "#EF4444", "severity": AlertSeverity.CRITICAL},
    AnomalyType.OVERCROWDING:       {"label": "Overcrowding",         "color": "#FBBF24", "severity": AlertSeverity.MEDIUM},
    AnomalyType.DEBRIS:             {"label": "Road Debris",          "color": "#FBBF24", "severity": AlertSeverity.MEDIUM},
    AnomalyType.PEDESTRIAN_SPILL:   {"label": "Pedestrian Spillover", "color": "#F97316", "severity": AlertSeverity.HIGH},
}


# ── Engine Status ─────────────────────────────────────────────────────────────

class EngineStatus(str, Enum):
    ONLINE      = "online"
    OFFLINE     = "offline"
    READY       = "ready"        # Placeholder — AI not yet integrated
    ACTIVE      = "active"       # AI fully operational
    DEGRADED    = "degraded"
    DISABLED    = "disabled"


# ── Signal Control ────────────────────────────────────────────────────────────

class SignalControlMode(str, Enum):
    AI        = "ai"
    MANUAL    = "manual"
    ADAPTIVE  = "adaptive"
    FIXED     = "fixed"


class RecommendationStatus(str, Enum):
    PENDING  = "pending"
    APPLIED  = "applied"
    REJECTED = "rejected"
    EXPIRED  = "expired"


# ── Simulation ────────────────────────────────────────────────────────────────

class ScenarioStatus(str, Enum):
    PENDING  = "pending"
    RUNNING  = "running"
    COMPLETE = "complete"
    FAILED   = "failed"


class ScenarioType(str, Enum):
    INFRASTRUCTURE = "infrastructure"
    EVENT          = "event"
    POLICY         = "policy"
    EMERGENCY      = "emergency"


# ── AI Confidence Thresholds ──────────────────────────────────────────────────

CONFIDENCE_THRESHOLDS = {
    "high":   0.90,   # ≥ 90% — high confidence, auto-act possible
    "medium": 0.75,   # 75–89% — recommend, await confirmation
    "low":    0.60,   # 60–74% — flag for review
    "reject": 0.60,   # < 60% — do not surface to operator
}


# ── System ────────────────────────────────────────────────────────────────────

APP_VERSION = "1.0.0"
API_PREFIX  = "/api"
API_VERSION = "v1"
