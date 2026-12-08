# =============================================
# API: measure.py
# GET /api/v1/measure
# =============================================

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.services.sustainability_service import sustainability_engine
from app.utils.response import error_response, success_response

router = APIRouter(prefix="/measure", tags=["Measure"])
logger = get_logger("API.Measure")


@router.get(
    "",
    summary="Get sustainability and emissions metrics",
    description=(
        "Returns today's sustainability KPIs, hourly emission data (CO₂, NOₓ, PM2.5, avoided), "
        "weekly trend data, emission attribution by AI action, and CPCB compliance status."
    ),
)
def get_measure():
    """GET /api/v1/measure"""
    try:
        logger.info("REQUEST /measure")
        data = sustainability_engine.get_measure_data()
        return success_response(data.model_dump(), "Sustainability data loaded")
    except Exception as exc:
        logger.error(f"Measure error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )
