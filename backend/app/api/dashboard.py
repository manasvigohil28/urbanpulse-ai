# =============================================
# API: dashboard.py
# GET /api/v1/dashboard
# Single endpoint → dashboard_service.get_dashboard_state()
# =============================================

from fastapi import APIRouter
from app.core.logging import get_logger
from app.services.dashboard_service import dashboard_service
from app.utils.response import success_response, error_response
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
logger = get_logger("API.Dashboard")


@router.get(
    "",
    summary="Get full city dashboard state",
    description=(
        "Returns the complete Mission Control dashboard in a single response. "
        "Includes city health score, system status, KPI metrics, active alerts "
        "(with AI decision traces), recent events, and signal recommendations."
    ),
)
def get_dashboard():
    """
    GET /api/v1/dashboard

    Calls DashboardEngine.get_dashboard_state() which orchestrates all
    sub-engines internally. One request → complete city snapshot.
    """
    try:
        logger.info("REQUEST /dashboard")
        state = dashboard_service.get_dashboard_state()
        return success_response(state.model_dump(), "Dashboard state loaded")
    except Exception as exc:
        logger.error(f"Dashboard error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )
