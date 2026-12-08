# =============================================
# UTILS: timing.py
# Synchronous timing decorator for engine methods.
# Logs engine name + elapsed time without requiring async.
# =============================================

import time
from functools import wraps
from typing import Callable, Any


def timed(label: str | None = None) -> Callable:
    """
    Decorator that measures wall-clock time of an engine method call.
    Attaches `_response_time_ms` to the return value if it's a dict,
    otherwise just logs the timing.

    Usage:
        @timed("get_dashboard_state")
        def get_dashboard_state(self): ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            name = label or func.__qualname__
            start = time.perf_counter()
            result = func(*args, **kwargs)
            elapsed_ms = (time.perf_counter() - start) * 1000

            # Attach timing metadata if result is a dict (won't mutate Pydantic models)
            if isinstance(result, dict):
                result["_response_time_ms"] = round(elapsed_ms, 2)

            return result
        return wrapper
    return decorator
