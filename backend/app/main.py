"""UDAAN 2027 — FastAPI Application Entrypoint."""

from contextlib import asynccontextmanager
import threading

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import FRONTEND_DIR, get_settings
from app.core.exceptions import UdaanException
from app.database.base import Base
from app.database.session import SessionLocal, engine
import app.models  # noqa: F401 - ensure all 11 models are registered
from app.routers import (
    analytics,
    attendance,
    daily_plans,
    dashboard,
    health,
    monthly,
    projects,
    roadmap,
    settings as settings_router,
    study_sessions,
    tasks,
    weekly,
)
from app.services.seed_service import seed_roadmap_and_year

settings = get_settings()

_db_init_lock = threading.Lock()
_db_initialized = False


def ensure_db_initialized() -> None:
    """Safely create tables & idempotently seed once (works with or without ASGI lifespan)."""
    global _db_initialized
    if _db_initialized:
        return
    with _db_init_lock:
        if _db_initialized:
            return
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            seed_roadmap_and_year(db, year=settings.MISSION_YEAR)
        finally:
            db.close()
        _db_initialized = True


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_db_initialized()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        f"{settings.APP_TAGLINE} Personal API for tracking a 365-day journey "
        "toward becoming a job-ready Python Full Stack Developer."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_origins != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def _lazy_init_middleware(request: Request, call_next):
    # Guarantees /tmp SQLite is initialized even if a serverless host skips lifespan startup
    if request.url.path.startswith("/api/"):
        ensure_db_initialized()
    return await call_next(request)


@app.exception_handler(UdaanException)
async def udaan_exception_handler(request: Request, exc: UdaanException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.code, "detail": exc.message},
    )


# Register all 12 API router groups
app.include_router(health.router)
app.include_router(dashboard.router)
app.include_router(roadmap.router)
app.include_router(daily_plans.router)
app.include_router(tasks.router)
app.include_router(attendance.router)
app.include_router(weekly.router)
app.include_router(monthly.router)
app.include_router(projects.router)
app.include_router(study_sessions.router)
app.include_router(analytics.router)
app.include_router(settings_router.router)

# Serve Frontend Static Assets
for subdir in ("css", "js", "assets", "pages"):
    dir_path = FRONTEND_DIR / subdir
    if dir_path.exists():
        app.mount(f"/{subdir}", StaticFiles(directory=str(dir_path)), name=subdir)


@app.get("/", include_in_schema=False)
def serve_index():
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return JSONResponse(
        {"app": settings.APP_NAME, "message": "Frontend index.html not found. API docs at /api/docs"}
    )


@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str):
    if full_path.startswith("api/"):
        return JSONResponse(status_code=404, content={"detail": "API endpoint not found"})
    candidate = (FRONTEND_DIR / full_path).resolve()
    if candidate.is_file() and str(candidate).startswith(str(FRONTEND_DIR.resolve())):
        return FileResponse(str(candidate))
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return JSONResponse(status_code=404, content={"detail": "Not found"})
