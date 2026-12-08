# =============================================
# CORE: config.py
# Application settings — loaded once at startup via python-dotenv.
# Swap environment variables to move from dev → staging → production
# without changing any application code.
# =============================================

import os
from datetime import datetime, timezone
from functools import lru_cache
from typing import List

from dotenv import load_dotenv
from pydantic import field_validator
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    """
    Central configuration object.
    All values come from environment variables (with sensible defaults).
    Add a new env var here — it propagates everywhere via `get_settings()`.
    """

    # ── Identity ──────────────────────────────────────────────────────────────
    APP_NAME: str = "UrbanPulse AI API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "Backend API powering UrbanPulse AI Mission Control"
    CITY_NAME: str = "Mumbai"

    # ── API Versioning ────────────────────────────────────────────────────────
    API_PREFIX: str = "/api"
    API_VERSION: str = "v1"

    @property
    def API_V1_STR(self) -> str:
        """Computed: /api/v1  — never hardcoded anywhere else."""
        return f"{self.API_PREFIX}/{self.API_VERSION}"

    # ── Server ────────────────────────────────────────────────────────────────
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    RELOAD: bool = True

    # ── CORS ─────────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:3003",
        "http://localhost:5173",   # Vite default
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3002",
        "http://127.0.0.1:3003",
        "http://127.0.0.1:5173",
        # Production domains added here in future phases
    ]

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "structured"   # "structured" | "plain"

    # ── AI Engine Flags ───────────────────────────────────────────────────────
    # Flip these to "active" when real engines are integrated
    VISION_ENGINE_STATUS: str = "ready"          # placeholder | active
    PREDICTION_ENGINE_STATUS: str = "ready"      # placeholder | active
    OPTIMIZATION_ENGINE_STATUS: str = "ready"    # placeholder | active
    SIMULATION_ENGINE_STATUS: str = "ready"      # placeholder | active
    COPILOT_ENGINE_STATUS: str = "ready"         # placeholder | active

    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql://user:password@localhost/urbanpulse"
    DATABASE_ENABLED: bool = False  # Phase 1: disabled

    # ── Internal ─────────────────────────────────────────────────────────────
    STARTUP_TIME: datetime = datetime.now(timezone.utc)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"

    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        valid = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in valid:
            raise ValueError(f"LOG_LEVEL must be one of {valid}")
        return upper


@lru_cache()
def get_settings() -> Settings:
    """
    Returns a cached Settings singleton.
    Use via dependency injection: `settings: Settings = Depends(get_settings)`
    Or directly: `from app.core.config import get_settings; s = get_settings()`
    """
    return Settings()


# Convenience module-level instance for imports that don't use DI
settings = get_settings()
