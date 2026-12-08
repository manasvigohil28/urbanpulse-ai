# =============================================
# API: observe.py
# GET /api/v1/observe
# Single endpoint → observation_engine.get_observe_data()
# =============================================

from fastapi import APIRouter, Path
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.services.observe_service import observation_engine
from app.utils.response import error_response, success_response

router = APIRouter(prefix="/observe", tags=["Observe"])
logger = get_logger("API.Observe")


@router.get(
    "",
    summary="Get camera feeds and observation results",
    description=(
        "Returns all camera feeds with live ObservationResult contracts per camera "
        "(vehicle count, queue length, lane density, anomaly detection), "
        "plus aggregate camera statistics."
    ),
)
def get_observe():
    """GET /api/v1/observe — full camera network snapshot."""
    try:
        logger.info("REQUEST /observe")
        data = observation_engine.get_observe_data()
        return success_response(data.model_dump(), "Observation data loaded")
    except Exception as exc:
        logger.error(f"Observe error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )


@router.get(
    "/{camera_id}",
    summary="Get single camera feed",
    description="Returns the full CameraFeed with ObservationResult for a specific camera ID.",
)
def get_camera(camera_id: str = Path(..., description="Camera ID (e.g. cam-001)")):
    """GET /api/v1/observe/{camera_id}"""
    try:
        logger.info(f"REQUEST /observe/{camera_id}")
        feed = observation_engine.get_feed(camera_id)
        if not feed:
            return JSONResponse(
                status_code=404,
                content=error_response(404, "Not Found", f"Camera '{camera_id}' does not exist"),
            )
        return success_response(feed.model_dump(), f"Camera {camera_id} loaded")
    except Exception as exc:
        logger.error(f"Camera fetch error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )
