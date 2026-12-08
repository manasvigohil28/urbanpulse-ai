# =============================================
# API: optimize.py
# GET /api/v1/optimize
# =============================================

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.services.optimize_service import optimization_engine
from app.utils.response import error_response, success_response

router = APIRouter(prefix="/optimize", tags=["Optimize"])
logger = get_logger("API.Optimize")


@router.get(
    "",
    summary="Get signal optimization recommendations",
    description=(
        "Returns OptimizationResult contracts for all AI-recommended signal plan changes. "
        "Each result includes current vs optimized cycle, per-phase green times, "
        "estimated delay reduction, fuel savings, CO₂ impact, and an AI decision trace."
    ),
)
def get_optimize():
    """GET /api/v1/optimize — optimization engine recommendations."""
    try:
        logger.info("REQUEST /optimize")
        data = optimization_engine.get_optimize_data()
        return success_response(data.model_dump(), "Optimization data loaded")
    except Exception as exc:
        logger.error(f"Optimize error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )
