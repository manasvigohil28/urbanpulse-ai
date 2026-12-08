# =============================================
# API: simulate.py
# GET  /api/v1/simulate  — scenario library + chart data
# POST /api/v1/simulate  — run a new simulation
# =============================================

from fastapi import APIRouter, Body
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.services.simulation_service import simulation_engine
from app.utils.response import error_response, success_response

router = APIRouter(prefix="/simulate", tags=["Simulate"])
logger = get_logger("API.Simulate")


@router.get(
    "",
    summary="Get simulation data — scenario types and saved results",
    description=(
        "Returns scenario type templates, all saved/completed scenarios with "
        "full before/after SimulationComparison data, and chart data for rendering."
    ),
)
def get_simulate():
    """GET /api/v1/simulate"""
    try:
        logger.info("REQUEST GET /simulate")
        data = simulation_engine.get_simulate_data()
        return success_response(data.model_dump(), "Simulation data loaded")
    except Exception as exc:
        logger.error(f"Simulate error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )


@router.post(
    "",
    summary="Run a new simulation scenario",
    description=(
        "Accepts simulation parameters and runs a Monte Carlo analysis. "
        "Returns a SimulationRunResult with before/after comparison. "
        "Future: delegates to SUMO discrete-event simulation engine."
    ),
)
def run_simulation(params: dict = Body(..., example={
    "name": "New Bus Lane — LBS Marg",
    "type": "policy",
    "iterations": 500,
})):
    """POST /api/v1/simulate"""
    try:
        logger.info(f"REQUEST POST /simulate — scenario: {params.get('name', 'unnamed')}")
        result = simulation_engine.run_simulation(params)
        return success_response(result.model_dump(), "Simulation completed")
    except Exception as exc:
        logger.error(f"Simulation run error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Simulation Failed", str(exc)),
        )
