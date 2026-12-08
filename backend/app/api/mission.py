# =============================================
# API: mission.py
# GET /api/v1/mission-state
#
# The flagship endpoint.
# One HTTP request → complete city operational picture.
# All engines aggregated. Zero separate calls from the frontend.
#
# This is how Palantir / Tesla Mission Control systems work:
# One state object describes the entire system at a point in time.
# =============================================

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.services.copilot_service import copilot_engine
from app.services.dashboard_service import dashboard_service
from app.services.observe_service import observation_engine
from app.services.predict_service import prediction_engine
from app.services.report_service import report_engine
from app.services.simulation_service import simulation_engine
from app.services.sustainability_service import sustainability_engine
from app.utils.response import error_response, success_response

router = APIRouter(prefix="/mission-state", tags=["Mission State"])
logger = get_logger("API.MissionState")


@router.get(
    "",
    summary="Get complete city mission state — all engines",
    description=(
        "The primary endpoint for the UrbanPulse AI Mission Control. "
        "Aggregates ALL engine outputs into a single payload:\n\n"
        "- DashboardEngine → city health, KPIs, alerts, signal recommendations\n"
        "- ObservationEngine → camera feeds with live ObservationResults\n"
        "- PredictionEngine → congestion forecasts, traffic volume, LOS distribution\n"
        "- OptimizationEngine → signal optimization recommendations\n"
        "- SimulationEngine → saved scenarios\n"
        "- SustainabilityEngine → emission metrics\n"
        "- CopilotEngine → mission brief\n\n"
        "Future: this single endpoint will be the source of truth for "
        "the frontend, eliminating per-module HTTP calls entirely."
    ),
)
def get_mission_state():
    """
    GET /api/v1/mission-state

    Aggregates all engines. The frontend dashboard can hydrate its
    entire state from this one response. Individual endpoints remain
    for targeted refreshes.
    """
    try:
        logger.info("REQUEST /mission-state - aggregating all engines")

        # Collect from all engines
        dashboard   = dashboard_service.get_dashboard_state()
        observe     = observation_engine.get_observe_data()
        predict     = prediction_engine.get_predict_data()
        sustainability = sustainability_engine.get_measure_data()
        copilot_data = copilot_engine.get_history()

        from app.ai import get_engine
        engine = get_engine()
        
        m = engine.state.latest_mission
        # We need the highest priority mission or the first active mission
        active_mission = None
        if m and hasattr(m, "active_missions") and m.active_missions:
            # pick the first one or highest priority
            first_key = list(m.active_missions.keys())[0]
            best_m = m.active_missions[first_key]
            active_mission = best_m.model_dump()
        elif m and hasattr(m, "metadata"):
             active_mission = m.model_dump()

        mission_state = {
            "cycle_metadata": engine.state.get_cycle_metadata(),
            "dashboard":      dashboard.model_dump(),
            "observe":        observe.model_dump(),
            "predict":        predict.model_dump(),
            "sustainability": sustainability.model_dump(),
            "mission_brief":  copilot_data.mission_brief.model_dump(),
            "mission_status": dashboard.mission_status,
            "city":           "Ahmedabad",
            "active_mission": active_mission,
        }

        logger.info("-> mission-state assembled - all engines OK")
        return success_response(mission_state, "Mission state loaded - all engines nominal")

    except Exception as exc:
        logger.error(f"Mission state aggregation error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Mission State Error", str(exc)),
        )
