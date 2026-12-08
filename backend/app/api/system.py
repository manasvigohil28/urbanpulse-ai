# =============================================
# API: system.py
# GET /api/v1/system/status
#
# Live subsystem health panel.
# Reinforces the Mission Control experience.
# Frontend can render a real-time system status bar.
# =============================================

from datetime import datetime, timezone, timedelta
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import get_logger
from app.utils.response import error_response, success_response

router = APIRouter(prefix="/system", tags=["System"])
logger = get_logger("API.System")


def _format_uptime(start: datetime) -> str:
    """Format uptime as HH:MM:SS."""
    delta = datetime.now(timezone.utc) - start
    total_seconds = int(delta.total_seconds())
    hours, rem = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


@router.get(
    "/status",
    summary="Get live subsystem health status",
    description=(
        "Returns the operational status of every subsystem in the UrbanPulse AI platform. "
        "Used by the Mission Control UI to display the system health panel. "
        "Status values: 'online' | 'offline' | 'ready' | 'active' | 'disabled'."
    ),
)
def get_system_status():
    """
    GET /api/v1/system/status

    Returns per-subsystem status. Flip engine status flags in config
    when real AI engines are integrated.
    """
    try:
        logger.info("REQUEST /system/status")
        uptime = _format_uptime(settings.STARTUP_TIME)

        status = {
            # Infrastructure
            "frontend":     "online",
            "backend":      "online",
            "database":     "disabled",   # Phase 2

            # AI Engines (status from config — flip to "active" when integrated)
            "vision":       settings.VISION_ENGINE_STATUS,
            "prediction":   settings.PREDICTION_ENGINE_STATUS,
            "optimization": settings.OPTIMIZATION_ENGINE_STATUS,
            "simulation":   settings.SIMULATION_ENGINE_STATUS,
            "copilot":      settings.COPILOT_ENGINE_STATUS,

            # Metadata
            "uptime":       uptime,
            "version":      settings.APP_VERSION,
            "environment":  "development" if settings.DEBUG else "production",
            "checked_at":   datetime.now(timezone.utc).isoformat(),
        }

        return success_response(status, "System status nominal")
    except Exception as exc:
        logger.error(f"System status error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "System Status Error", str(exc)),
        )
