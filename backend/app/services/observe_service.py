# =============================================
# ENGINE: observe_service.py
# Observation Engine.
# Converts the AI engine's ObservationResult dataclass into the API contract.
# =============================================

from datetime import datetime, timezone

from app.core.logging import get_logger, log_engine_call
from app.schemas.observe import (
    CameraFeed, CameraStats, ObservationResult, ObserveResponse,
)
from app.ai import get_engine

logger = get_logger("ObservationEngine")

# Average road length one queued vehicle occupies, including the gap to the
# vehicle ahead. Used to convert the engine's queue length (in vehicles) into
# the metres the API contract expects.
METRES_PER_QUEUED_VEHICLE = 6.5


def _to_api_observation(cam_id: str, obs) -> ObservationResult:
    """
    Map ai-engine `shared.schemas.observation.ObservationResult` (a dataclass)
    onto the backend's pydantic `ObservationResult`.

    These are two distinct classes that share a name — passing one where the
    other is expected raises a pydantic validation error, so the conversion
    has to be explicit.
    """
    present = [name for name, count in (
        ("car", obs.cars), ("truck", obs.trucks),
        ("bus", obs.buses), ("motorcycle", obs.bikes),
    ) if count > 0]

    incidents = list(obs.incidents or [])

    return ObservationResult(
        camera_id=cam_id,
        vehicle_count=max(0, obs.vehicle_count),
        queue_length_meters=round(max(0, obs.queue_length) * METRES_PER_QUEUED_VEHICLE, 1),
        # engine reports 0–100 %, contract expects a 0–1 ratio
        lane_density=min(1.0, max(0.0, obs.lane_density / 100.0)),
        average_speed_kmh=max(0.0, round(obs.average_speed, 1)),
        detected_objects=present,
        anomaly_detected=bool(incidents),
        anomaly_type=incidents[0] if incidents else None,
        anomaly_confidence=0.75 if incidents else 0.0,
        confidence=min(1.0, max(0.0, obs.confidence)),
        timestamp=obs.timestamp,
    )


class ObservationEngine:
    @log_engine_call(logger, "get_observe_data")
    def get_observe_data(self) -> ObserveResponse:
        feeds = self.get_feeds()
        anomalies = [f for f in feeds if f.observation and f.observation.anomaly_detected]
        return ObserveResponse(
            feeds=feeds,
            stats=self.get_stats(feeds),
            anomalies=anomalies,
        )

    def get_feeds(self) -> list[CameraFeed]:
        engine = get_engine()
        observations = engine.state.latest_observations
        if not observations:
            return self._get_fallback_feeds()

        configs = {}
        if engine.camera_manager and engine.camera_manager._engine_manager:
            configs = engine.camera_manager._engine_manager.configs

        feeds: list[CameraFeed] = []
        for cam_id, obs in observations.items():
            cfg = configs.get(cam_id)
            feeds.append(
                CameraFeed(
                    id=cam_id,
                    name=cam_id,
                    zone=getattr(cfg, "zone_type", "commercial").title() if cfg else "Commercial",
                    subzone=getattr(cfg, "road_type", "arterial").title() if cfg else "Arterial",
                    status="online",
                    ai_status="detecting",
                    lat=getattr(cfg, "lat", 23.0225) if cfg else 23.0225,
                    lng=getattr(cfg, "lng", 72.5714) if cfg else 72.5714,
                    resolution="1280x720",
                    fps=int(engine.metrics.fps),
                    observation=_to_api_observation(cam_id, obs),
                )
            )
        return feeds

    def _get_fallback_feeds(self) -> list[CameraFeed]:
        """Shown only during the observation-window warm-up at startup."""
        return [
            CameraFeed(
                id="cam-initialising", name="AI Engine warming up...",
                zone="Initialising", subzone="-",
                status="degraded", ai_status="loading",
                lat=23.0225, lng=72.5714, resolution="-", fps=0,
                observation=None,
            )
        ]

    def get_feed(self, camera_id: str) -> CameraFeed | None:
        return next((f for f in self.get_feeds() if f.id == camera_id), None)

    def get_stats(self, feeds: list[CameraFeed] | None = None) -> CameraStats:
        feeds = feeds if feeds is not None else self.get_feeds()
        return CameraStats(
            total=len(feeds),
            online=sum(1 for f in feeds if f.status == "online"),
            offline=sum(1 for f in feeds if f.status == "offline"),
            detecting=sum(1 for f in feeds if f.ai_status == "detecting"),
            anomalies=sum(1 for f in feeds if f.observation and f.observation.anomaly_detected),
        )

    def dismiss_anomaly(self, camera_id: str) -> dict:
        logger.info(f"-> Anomaly dismissed for camera {camera_id}")
        return {"success": True, "camera_id": camera_id,
                "dismissed_at": datetime.now(timezone.utc).isoformat()}


observation_engine = ObservationEngine()
