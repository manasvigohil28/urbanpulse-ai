# =============================================
# UTILS: response.py
# Standard response constructors.
# Every endpoint calls success_response() or error_response() —
# never constructs APIResponse manually.
# =============================================

from datetime import datetime, timezone
from typing import Any, Optional

from app.schemas.common import APIResponse, ErrorResponse


def success_response(data: Any, message: str = "") -> dict:
    """
    Build a standardised success envelope.

    Usage:
        return success_response(dashboard_state.model_dump(), "Dashboard loaded")
    """
    return {
        "success":   True,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data":      data,
        "message":   message,
    }


def error_response(code: int, error: str, detail: Optional[str] = None) -> dict:
    """
    Build a standardised error envelope.

    Usage:
        return JSONResponse(
            status_code=404,
            content=error_response(404, "Not Found", f"Camera {id} does not exist")
        )
    """
    return {
        "success":   False,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "error":     error,
        "code":      code,
        "detail":    detail,
    }
