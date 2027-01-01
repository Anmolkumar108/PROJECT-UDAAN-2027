from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.analytics import AnalyticsOut
from app.services.analytics_service import (
    export_attendance_csv,
    export_tasks_csv,
    get_analytics_data,
)

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("", response_model=AnalyticsOut)
def read_analytics(
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    year: int = Query(default=2027, ge=2027, le=2027),
    db: Session = Depends(get_db),
):
    return get_analytics_data(db, date_from=date_from, date_to=date_to, year=year)


@router.get("/export/attendance.csv")
def download_attendance_csv(
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    db: Session = Depends(get_db),
):
    csv_text = export_attendance_csv(db, date_from=date_from, date_to=date_to)
    return StreamingResponse(
        iter([csv_text]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="udaan_2027_attendance.csv"'},
    )


@router.get("/export/tasks.csv")
def download_tasks_csv(
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    db: Session = Depends(get_db),
):
    csv_text = export_tasks_csv(db, date_from=date_from, date_to=date_to)
    return StreamingResponse(
        iter([csv_text]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="udaan_2027_tasks.csv"'},
    )
