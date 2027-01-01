from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database.session import get_db
from app.models.daily import DailyPlan
from app.schemas.attendance import AttendanceRecordOut, AttendanceSummaryOut
from app.services.attendance_service import (
    get_yearly_attendance_summary,
    recalculate_attendance_for_date,
)
from app.services.dashboard_service import build_daily_plan_dict

router = APIRouter(prefix="/api/attendance", tags=["Attendance"])


@router.get("", response_model=AttendanceSummaryOut)
def read_attendance_summary(
    year: int = Query(default=2027, ge=2027, le=2027),
    month: Optional[int] = Query(default=None, ge=1, le=12),
    status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    return get_yearly_attendance_summary(db, year=year, month=month, status_filter=status)


@router.get("/{record_date}")
def read_attendance_day(record_date: date, db: Session = Depends(get_db)):
    record = recalculate_attendance_for_date(db, record_date, commit=True)
    plan = db.execute(
        select(DailyPlan)
        .options(
            selectinload(DailyPlan.tasks),
            selectinload(DailyPlan.phase),
            selectinload(DailyPlan.week),
        )
        .where(DailyPlan.plan_date == record_date)
    ).scalar_one_or_none()
    return {
        "attendance": AttendanceRecordOut.model_validate(record),
        "plan": build_daily_plan_dict(db, plan) if plan else None,
    }


@router.post("/recalculate/{record_date}", response_model=AttendanceRecordOut)
def force_recalculate_day(record_date: date, db: Session = Depends(get_db)):
    return recalculate_attendance_for_date(db, record_date, commit=True)
