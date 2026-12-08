# =============================================
# API: predict.py
# GET /api/v1/predict
# =============================================

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.services.predict_service import prediction_engine
from app.utils.response import error_response, success_response

router = APIRouter(prefix="/predict", tags=["Predict"])
logger = get_logger("API.Predict")


@router.get(
    "",
    summary="Get traffic predictions and congestion forecast",
    description=(
        "Returns all active PredictionResult contracts with AI decision traces, "
        "hourly traffic volume (today vs baseline), top congested intersections, "
        "and LOS distribution across the network."
    ),
)
def get_predict():
    """GET /api/v1/predict — full prediction engine snapshot."""
    try:
        logger.info("REQUEST /predict")
        data = prediction_engine.get_predict_data()
        return success_response(data.model_dump(), "Prediction data loaded")
    except Exception as exc:
        logger.error(f"Predict error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )
