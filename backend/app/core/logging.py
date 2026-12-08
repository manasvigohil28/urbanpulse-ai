# =============================================
# CORE: logging.py
# Structured engine-level logger factory.
# Every engine gets its own named logger with consistent formatting.
#
# Output format:
#   [08:34:11] [DashboardEngine] REQUEST /dashboard
#              → get_dashboard_state()
#              → Response time: 12 ms
#              → 200 OK
# =============================================

import logging
import sys
import time
from datetime import datetime, timezone
from functools import wraps
from typing import Callable, Any

from app.core.config import settings


# ── ANSI colour codes (disabled in production) ────────────────────────────────
_RESET  = "\033[0m"
_BOLD   = "\033[1m"
_CYAN   = "\033[36m"
_GREEN  = "\033[32m"
_YELLOW = "\033[33m"
_RED    = "\033[31m"
_DIM    = "\033[2m"

LEVEL_COLOURS = {
    "DEBUG":    _DIM,
    "INFO":     _CYAN,
    "WARNING":  _YELLOW,
    "ERROR":    _RED,
    "CRITICAL": _BOLD + _RED,
}


class UrbanPulseFormatter(logging.Formatter):
    """
    Custom log formatter producing structured, coloured output.
    Each line includes timestamp, engine name, level, and message.
    """

    def format(self, record: logging.LogRecord) -> str:
        ts = datetime.now(timezone.utc).strftime("%H:%M:%S")
        level = record.levelname
        colour = LEVEL_COLOURS.get(level, "") if sys.stderr.isatty() else ""
        reset  = _RESET if sys.stderr.isatty() else ""

        engine = getattr(record, "engine", record.name)
        msg    = record.getMessage()

        return f"[{ts}] {colour}[{engine}]{reset} {msg}"


def _configure_root_logger() -> None:
    """Set up root logger once at import time."""
    root = logging.getLogger("urbanpulse")
    if root.handlers:
        return  # already configured

    root.setLevel(settings.LOG_LEVEL)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(UrbanPulseFormatter())
    root.addHandler(handler)
    root.propagate = False


_configure_root_logger()


def get_logger(engine_name: str) -> logging.Logger:
    """
    Returns a named child logger for an engine or module.

    Usage:
        logger = get_logger("DashboardEngine")
        logger.info("get_dashboard_state() called")

    Each engine's logs are prefixed with its name, making multi-engine
    debugging trivial when YOLO, ML models, and optimizers run concurrently.
    """
    return logging.getLogger(f"urbanpulse.{engine_name}")


# ── Request lifecycle logger ──────────────────────────────────────────────────

_request_logger = get_logger("API")


def log_request(method: str, path: str, status_code: int, duration_ms: float) -> None:
    """
    Logs a completed HTTP request with timing.
    Called by the middleware in main.py.
    """
    colour = _GREEN if status_code < 400 else (_YELLOW if status_code < 500 else _RED)
    reset  = _RESET if sys.stderr.isatty() else ""
    dim    = _DIM   if sys.stderr.isatty() else ""

    _request_logger.info(
        f"{colour}{method}{reset} {path} "
        f"{dim}-> {duration_ms:.0f} ms -> {colour}{status_code}{reset}"
    )


# ── Engine timing decorator ───────────────────────────────────────────────────

def log_engine_call(logger: logging.Logger, method_name: str) -> Callable:
    """
    Decorator that logs engine method calls with response time.

    Usage:
        @log_engine_call(logger, "get_dashboard_state")
        def get_dashboard_state(self): ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            logger.info(f"-> {method_name}() called")
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                elapsed = (time.perf_counter() - start) * 1000
                logger.info(f"-> {method_name}() completed in {elapsed:.1f} ms")
                return result
            except Exception as exc:
                elapsed = (time.perf_counter() - start) * 1000
                logger.error(f"-> {method_name}() FAILED after {elapsed:.1f} ms — {exc}")
                raise
        return wrapper
    return decorator
