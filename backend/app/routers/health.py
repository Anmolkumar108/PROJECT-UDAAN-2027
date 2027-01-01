from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.timezone import now_ist, to_ist_iso
from app.database.session import get_db

router = APIRouter(prefix="/api/health", tags=["Health"])


@router.get("")
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    db.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "tagline": settings.APP_TAGLINE,
        "environment": settings.APP_ENV,
        "timezone": settings.APP_TIMEZONE,
        "server_time_ist": to_ist_iso(now_ist()),
        "database": "connected",
    }
