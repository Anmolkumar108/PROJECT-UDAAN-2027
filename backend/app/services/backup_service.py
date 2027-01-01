"""Database backup and JSON export service."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.timezone import now_ist, to_ist_iso
from app.models import (
    AppSettings,
    AttendanceRecord,
    DailyPlan,
    DailyTask,
    MonthlyReview,
    Project,
    RoadmapPhase,
    RoadmapTopic,
    RoadmapWeek,
    StudySession,
    WeeklyReview,
)


def create_sqlite_backup() -> dict:
    """Create a consistent online backup of the SQLite database file."""
    settings = get_settings()
    db_path = settings.sqlite_db_path
    if db_path is None or not db_path.exists():
        raise FileNotFoundError("SQLite database file not found.")

    settings.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = now_ist().strftime("%Y%m%d_%H%M%S")
    filename = f"udaan_2027_backup_{timestamp}.db"
    backup_path = settings.BACKUP_DIR / filename

    source_conn = sqlite3.connect(str(db_path))
    dest_conn = sqlite3.connect(str(backup_path))
    try:
        source_conn.backup(dest_conn)
    finally:
        dest_conn.close()
        source_conn.close()

    size_bytes = backup_path.stat().st_size
    return {
        "filename": filename,
        "path": str(backup_path),
        "size_bytes": size_bytes,
        "created_at": to_ist_iso(now_ist()),
        "message": f"Database backup saved to backups/{filename}",
    }


def _serialize_value(value):
    if value is None:
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _model_to_dict(obj) -> dict:
    return {
        col.name: _serialize_value(getattr(obj, col.name))
        for col in obj.__table__.columns
    }


def create_json_export(db: Session) -> dict:
    """Export all tables as a structured JSON backup archive."""
    settings = get_settings()
    settings.BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    payload = {
        "exported_at": to_ist_iso(now_ist()),
        "application": settings.APP_NAME,
        "tagline": settings.APP_TAGLINE,
        "tables": {
            "roadmap_phases": [_model_to_dict(r) for r in db.execute(select(RoadmapPhase)).scalars().all()],
            "roadmap_weeks": [_model_to_dict(r) for r in db.execute(select(RoadmapWeek)).scalars().all()],
            "roadmap_topics": [_model_to_dict(r) for r in db.execute(select(RoadmapTopic)).scalars().all()],
            "daily_plans": [_model_to_dict(r) for r in db.execute(select(DailyPlan)).scalars().all()],
            "daily_tasks": [_model_to_dict(r) for r in db.execute(select(DailyTask)).scalars().all()],
            "attendance_records": [_model_to_dict(r) for r in db.execute(select(AttendanceRecord)).scalars().all()],
            "study_sessions": [_model_to_dict(r) for r in db.execute(select(StudySession)).scalars().all()],
            "projects": [_model_to_dict(r) for r in db.execute(select(Project)).scalars().all()],
            "weekly_reviews": [_model_to_dict(r) for r in db.execute(select(WeeklyReview)).scalars().all()],
            "monthly_reviews": [_model_to_dict(r) for r in db.execute(select(MonthlyReview)).scalars().all()],
            "app_settings": [_model_to_dict(r) for r in db.execute(select(AppSettings)).scalars().all()],
        },
    }

    timestamp = now_ist().strftime("%Y%m%d_%H%M%S")
    filename = f"udaan_2027_export_{timestamp}.json"
    out_path = settings.BACKUP_DIR / filename
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    return {
        "filename": filename,
        "path": str(out_path),
        "size_bytes": out_path.stat().st_size,
        "created_at": payload["exported_at"],
        "message": f"JSON export saved to backups/{filename}",
    }


def list_backups() -> List[dict]:
    """List existing backups sorted newest first."""
    settings = get_settings()
    settings.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    items: List[dict] = []
    for path in sorted(settings.BACKUP_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if path.is_file() and path.suffix in (".db", ".json", ".sqlite"):
            stat = path.stat()
            created = datetime.fromtimestamp(stat.st_mtime)
            items.append(
                {
                    "filename": path.name,
                    "size_bytes": stat.st_size,
                    "created_at": to_ist_iso(created),
                    "backup_type": "SQLite DB" if path.suffix in (".db", ".sqlite") else "JSON Export",
                }
            )
    return items


def get_database_info() -> dict:
    """Return non-sensitive database metadata for Settings."""
    settings = get_settings()
    db_path = settings.sqlite_db_path
    size_bytes = db_path.stat().st_size if db_path and db_path.exists() else 0
    return {
        "engine": "SQLite",
        "database_file": db_path.name if db_path else "external",
        "size_bytes": size_bytes,
        "size_kb": round(size_bytes / 1024.0, 2),
        "timezone": settings.APP_TIMEZONE,
        "backup_directory": "backups/",
    }
