from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.constants import (
    MOOD_OPTIONS,
    PROJECT_STATUSES,
    ROADMAP_STATUSES,
    TASK_CATEGORIES,
    TASK_PRIORITIES,
)
from app.database.session import get_db
from app.schemas.dashboard import DashboardOut
from app.services.dashboard_service import get_dashboard_data

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardOut)
def read_dashboard(db: Session = Depends(get_db)):
    return get_dashboard_data(db)


@router.get("/meta")
def read_metadata():
    """Return shared dropdown constants for frontend forms."""
    return {
        "categories": TASK_CATEGORIES,
        "priorities": TASK_PRIORITIES,
        "project_statuses": PROJECT_STATUSES,
        "roadmap_statuses": ROADMAP_STATUSES,
        "moods": MOOD_OPTIONS,
    }
