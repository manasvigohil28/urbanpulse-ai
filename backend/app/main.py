# =============================================
# MAIN: app/main.py
# UrbanPulse AI FastAPI Application Entry Point
#
# Sets up:
#   - FastAPI with OpenAPI metadata
#   - CORS middleware
#   - Request logging middleware
#   - Centralised exception handlers (404, 422, 500)
#   - All API routers under /api/v1
#   - GET /health probe
# =============================================

import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import copilot, dashboard, measure, mission, observe, optimize, predict, reports, simulate, system
from app.core.config import settings
from app.core.logging import get_logger, log_request
from app.utils.response import error_response

logger = get_logger("App")


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────

from app.ai import get_engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs on startup and shutdown."""
    logger.info("=" * 60)
    logger.info(f"  {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"  API prefix: {settings.API_V1_STR}")
    logger.info(f"  Swagger:    http://localhost:{settings.PORT}/docs")
    logger.info(f"  Health:     http://localhost:{settings.PORT}/health")
    logger.info("=" * 60)
    logger.info("Initializing AI Engine...")
    
    engine = get_engine()
    await engine.startup(env="development")
    
    logger.info("All engines initialised — system nominal")
    yield
    logger.info("UrbanPulse AI backend shutting down")
    
    await engine.shutdown()


# ── FastAPI Application ───────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Health",         "description": "System health probe"},
        {"name": "Mission State",  "description": "Aggregate city operational state — all engines"},
        {"name": "Dashboard",      "description": "Mission Control dashboard — city health, KPIs, alerts"},
        {"name": "Observe",        "description": "Camera network — ObservationResult contracts"},
        {"name": "Predict",        "description": "Prediction Engine — congestion forecasts"},
        {"name": "Optimize",       "description": "Optimization Engine — signal recommendations"},
        {"name": "Simulate",       "description": "Simulation Engine — scenario analysis"},
        {"name": "Measure",        "description": "Sustainability Engine — emissions and compliance"},
        {"name": "Copilot",        "description": "AI Copilot Engine — mission brief and chat"},
        {"name": "Reports",        "description": "Report Engine — templates and generated reports"},
        {"name": "System",         "description": "Subsystem health and status"},
    ],
)


# ── CORS ──────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request Logging Middleware ────────────────────────────────────────────────

@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    """Logs every request with method, path, status code, and response time."""
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    log_request(request.method, request.url.path, response.status_code, duration_ms)
    return response


# ── Exception Handlers ────────────────────────────────────────────────────────

@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=error_response(404, "Not Found", f"Route '{request.url.path}' does not exist"),
    )


@app.exception_handler(405)
async def method_not_allowed_handler(request: Request, exc):
    return JSONResponse(
        status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
        content=error_response(405, "Method Not Allowed", f"{request.method} is not allowed on this endpoint"),
    )


@app.exception_handler(422)
async def validation_error_handler(request: Request, exc):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response(422, "Validation Error", "Request body failed schema validation"),
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    logger.error(f"Unhandled exception on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response(500, "Internal Server Error", "An unexpected error occurred"),
    )


# ── Health Endpoint ───────────────────────────────────────────────────────────

@app.get(
    "/health",
    tags=["Health"],
    summary="System health probe",
    description="Load balancer / uptime monitor probe. Returns full subsystem health.",
)
def health_check():
    """
    GET /health

    Returns enriched health map including engine status and uptime.
    """
    from app.api.system import _format_uptime
    from app.ai import get_engine

    engine = get_engine()
    state = engine.state
    metrics = engine.metrics
    runtime = engine.health.status.value if getattr(engine, "health", None) else "unknown"

    return {
        "status":     "healthy",
        "service":    settings.APP_NAME,
        "version":    settings.APP_VERSION,
        "frontend":   "connected",
        "backend":    "running",
        "ai_engine":  runtime,
        "database":   "disabled",
        "uptime":     _format_uptime(settings.STARTUP_TIME),
        "checked_at": datetime.now(timezone.utc).isoformat(),
        # Live runtime telemetry — consumed by the Health and Runtime pages
        "pipeline": {
            "cycle_id":        state.cycle_id,
            "cameras":         state.camera_count,
            "latency_ms":      round(state.pipeline_latency, 1),
            "fps":             round(metrics.fps, 2),
            "avg_latency_ms":  round(metrics.average_latency, 1),
            "total_frames":    metrics.total_frames,
            "pipeline_version": state.pipeline_version,
            "schema_version":  state.schema_version,
        },
        "engines": {
            "vision":       "ready" if state.latest_detections else "warming",
            "understanding": "ready" if state.latest_observations else "warming",
            "prediction":   "ready" if state.latest_prediction else "warming",
            "optimization": "ready" if state.latest_optimization else "warming",
            "decision":     "ready" if state.latest_mission else "warming",
        },
    }


# ── API Routers ───────────────────────────────────────────────────────────────

PREFIX = settings.API_V1_STR

app.include_router(mission.router,   prefix=PREFIX)
app.include_router(dashboard.router, prefix=PREFIX)
app.include_router(observe.router,   prefix=PREFIX)
app.include_router(predict.router,   prefix=PREFIX)
app.include_router(optimize.router,  prefix=PREFIX)
app.include_router(simulate.router,  prefix=PREFIX)
app.include_router(measure.router,   prefix=PREFIX)
app.include_router(copilot.router,   prefix=PREFIX)
app.include_router(reports.router,   prefix=PREFIX)
app.include_router(system.router,    prefix=PREFIX)

# Force reload
