# UrbanPulse AI — Backend (FastAPI)

Start: uvicorn app.main:app --reload

## Structure
- pp/api/ — Route handlers by domain
- pp/models/ — SQLAlchemy ORM models
- pp/schemas/ — Pydantic request/response schemas
- pp/services/ — Business logic layer
- pp/database/ — DB connection + migrations
- pp/middleware/ — Auth, logging, CORS
- pp/config/ — Settings (from .env)
- pp/utils/ — Shared utilities
