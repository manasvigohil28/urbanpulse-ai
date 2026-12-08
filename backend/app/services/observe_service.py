# =============================================
# ENGINE: observe_service.py
# Observation Engine.
# Wraps YOLO inference results into ObservationResult contracts.
# =============================================

from datetime import datetime, timezone

from app.core.logging import get_logger, log_engine_call
from app.schemas.observe import (
    CameraFeed, CameraStats, ObservationResult, ObserveResponse,
)
from app.ai import get_engine

logger = get_logger("ObservationEngine")


class ObservationEngine:
    @log_engine_call(logger, "get_observe_data")
    def get_observe_data(self) -> ObserveResponse:
        feeds = self.get_feeds()
        anomalies = [f for f in feeds if f.observation and getattr(f.observation, "anomaly_detected", False)]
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

        feeds = []
        for cam_id, obs in observations.items():
            feeds.append(
                CameraFeed(
                    id=cam_id, name=cam_id.replace("_", " ").title(),
                    zone="AI Zone", subzone="Active",
                    status="online", ai_status="detecting" if obs else "idle",
                    lat=19.12, lng=72.84, resolution="1080p", fps=int(engine.metrics.fps),
                    observation=obs
                )
            )
        return feeds

    def _get_fallback_feeds(self) -> list[CameraFeed]:
        ts = datetime.now(timezone.utc).isoformat()
        return [
            CameraFeed(
                id="cam-loading", name="Waiting for AI Engine...",
                zone="Initializing", subzone="...",
                status="online", ai_status="loading",
                lat=19.12, lng=72.84, resolution="1080p", fps=0,
                observation=None,
            )
        ]

    def get_feed(self, camera_id: str) -> CameraFeed | None:
        return next((f for f in self.get_feeds() if f.id == camera_id), None)

    def get_stats(self, feeds: list[CameraFeed] | None = None) -> CameraStats:
        feeds = feeds or self.get_feeds()
        return CameraStats(
            total=len(feeds),
            online=sum(1 for f in feeds if f.status == "online"),
            offline=sum(1 for f in feeds if f.status == "offline"),
            detecting=sum(1 for f in feeds if f.ai_status == "detecting"),
            anomalies=sum(1 for f in feeds if f.observation and getattr(f.observation, "anomaly_detected", False)),
        )

    def dismiss_anomaly(self, camera_id: str) -> dict:
        logger.info(f"→ Anomaly dismissed for camera {camera_id}")
        return {"success": True, "camera_id": camera_id,
                "dismissed_at": datetime.now(timezone.utc).isoformat()}


observation_engine = ObservationEngine()
