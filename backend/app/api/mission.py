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
from app.services.optimize_service import optimization_engine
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
    logger.info("REQUEST /mission-state - aggregating all engines")

    from app.ai import get_engine
    engine = get_engine()

    degraded: list[str] = []

    def section(label, producer, dump=True):
        """
        Run one engine and never let its failure blank the whole payload.
        A broken engine yields null for its section and is named in
        `degraded`, so the operator can see exactly what is down.
        """
        try:
            value = producer()
            if value is None:
                return None
            return value.model_dump() if dump else value
        except Exception as exc:                       # noqa: BLE001
            logger.error(f"/mission-state: {label} failed - {exc}")
            degraded.append(label)
            return None

    def active_mission():
        m = engine.state.latest_mission
        chosen = None
        if m is not None and getattr(m, "active_missions", None):
            chosen = next(iter(m.active_missions.values()))
        elif m is not None and hasattr(m, "metadata"):
            chosen = m
        if chosen is None:
            return None
        # CityMission is a dataclass, not a pydantic model
        if hasattr(chosen, "to_dict"):
            return chosen.to_dict()
        if hasattr(chosen, "model_dump"):
            return chosen.model_dump()
        return None

    dashboard = section("dashboard", dashboard_service.get_dashboard_state)

    mission_state = {
        "cycle_metadata": engine.state.get_cycle_metadata(),
        "dashboard":      dashboard,
        "observe":        section("observe", observation_engine.get_observe_data),
        "predict":        section("predict", prediction_engine.get_predict_data),
        "optimize":       section("optimize", optimization_engine.get_optimize_data),
        "sustainability": section("sustainability", sustainability_engine.get_measure_data),
        "mission_brief":  section("copilot", lambda: copilot_engine.get_history().mission_brief),
        "mission_status": (dashboard or {}).get("mission_status", "NOMINAL"),
        "city":           "Ahmedabad",
        "active_mission": section("mission", active_mission, dump=False),
        "degraded":       degraded,
    }

    if degraded:
        logger.warning(f"-> mission-state assembled with degraded engines: {degraded}")
        return success_response(
            mission_state,
            f"Mission state loaded - degraded: {', '.join(degraded)}",
        )

    logger.info("-> mission-state assembled - all engines OK")
    return success_response(mission_state, "Mission state loaded - all engines nominal")