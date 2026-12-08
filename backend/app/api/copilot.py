# =============================================
# API: copilot.py
# GET  /api/v1/copilot  — conversation history + mission brief
# POST /api/v1/copilot  — send message, get AI response
# =============================================

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.schemas.copilot import CopilotChatRequest
from app.services.copilot_service import copilot_engine
from app.utils.response import error_response, success_response

router = APIRouter(prefix="/copilot", tags=["Copilot"])
logger = get_logger("API.Copilot")


@router.get(
    "",
    summary="Get copilot history and mission brief",
    description=(
        "Returns the current AI Copilot conversation history and the AI-generated "
        "mission brief for the current shift. Mission brief includes watch zones, "
        "priority action, and AI decision trace."
    ),
)
def get_copilot():
    """GET /api/v1/copilot"""
    try:
        logger.info("REQUEST GET /copilot")
        data = copilot_engine.get_history()
        return success_response(data.model_dump(), "Copilot history loaded")
    except Exception as exc:
        logger.error(f"Copilot history error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )


@router.post(
    "",
    summary="Send a message to the AI Copilot",
    description=(
        "Accepts a user message and conversation history. Returns an AI response "
        "with structured reasoning (AIDecisionTrace). "
        "Future: delegates to Gemini / GPT-4 with city context injection."
    ),
)
def send_message(request: CopilotChatRequest):
    """POST /api/v1/copilot"""
    try:
        logger.info(f"REQUEST POST /copilot — message: {request.message[:60]}...")
        response = copilot_engine.send_message(request)
        return success_response(response.model_dump(), "AI response generated")
    except Exception as exc:
        logger.error(f"Copilot send error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Copilot Error", str(exc)),
        )
