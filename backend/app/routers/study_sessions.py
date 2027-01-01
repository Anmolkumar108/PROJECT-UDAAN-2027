from datetime import date, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.timezone import today_ist, week_date_range, week_number_for_date
from app.database.session import get_db
from app.models.daily import DailyPlan
from app.models.study import StudySession
from app.schemas.common import MessageResponse
from app.schemas.study import (
    StudyHoursSummaryOut,
    StudySessionCreate,
    StudySessionOut,
    StudySessionUpdate,
)
from app.services.attendance_service import recalculate_attendance_for_date
from app.services.dashboard_service import get_setting_value

router = APIRouter(prefix="/api/study-sessions", tags=["Study Sessions"])


def _calc_duration_minutes(started_at, ended_at) -> int:
    delta = (ended_at - started_at).total_seconds()
    minutes = int(round(delta / 60.0))
    if minutes <= 0:
        raise HTTPException(status_code=422, detail="Study session must be at least 1 minute long")
    if minutes > 1440:
        raise HTTPException(status_code=422, detail="Single study session cannot exceed 24 hours")
    return minutes


@router.get("", response_model=List[StudySessionOut])
def list_study_sessions(
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    category: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    stmt = select(StudySession)
    if date_from:
        stmt = stmt.where(StudySession.session_date >= date_from)
    if date_to:
        stmt = stmt.where(StudySession.session_date <= date_to)
    if category:
        stmt = stmt.where(StudySession.category == category)
    return db.execute(
        stmt.order_by(StudySession.session_date.desc(), StudySession.started_at.desc()).limit(limit)
    ).scalars().all()


@router.get("/summary", response_model=StudyHoursSummaryOut)
def read_study_summary(ref_date: Optional[date] = Query(default=None), db: Session = Depends(get_db)):
    target = ref_date or today_ist()
    daily_target_hours = float(get_setting_value(db, "daily_study_target_hours", "6.0") or 6.0)

    today_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date == target
        )
    ).scalar_one()

    wk_num = week_number_for_date(target, 2027) if target.year == 2027 else 1
    wk_start, wk_end = week_date_range(wk_num, 2027)
    week_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date.between(wk_start, wk_end)
        )
    ).scalar_one()

    m_start = date(target.year, target.month, 1)
    m_end = (date(target.year + 1, 1, 1) if target.month == 12 else date(target.year, target.month + 1, 1)) - timedelta(days=1)
    month_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date.between(m_start, m_end)
        )
    ).scalar_one()

    year_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date.between(date(2027, 1, 1), date(2027, 12, 31))
        )
    ).scalar_one()

    total_sessions = db.execute(select(func.count(StudySession.id))).scalar_one()

    cat_rows = db.execute(
        select(
            StudySession.category,
            func.coalesce(func.sum(StudySession.duration_minutes), 0),
            func.count(StudySession.id),
        )
        .group_by(StudySession.category)
        .order_by(func.sum(StudySession.duration_minutes).desc())
    ).all()
    category_breakdown = [
        {
            "category": row[0],
            "minutes": int(row[1]),
            "hours": round(int(row[1]) / 60.0, 2),
            "sessions": int(row[2]),
        }
        for row in cat_rows
    ]

    recent_start = target - timedelta(days=13)
    recent_rows = db.execute(
        select(
            StudySession.session_date,
            func.coalesce(func.sum(StudySession.duration_minutes), 0),
        )
        .where(StudySession.session_date.between(recent_start, target))
        .group_by(StudySession.session_date)
    ).all()
    by_day = {r[0]: int(r[1]) for r in recent_rows}
    recent_daily_totals = []
    cursor = recent_start
    while cursor <= target:
        mins = by_day.get(cursor, 0)
        recent_daily_totals.append(
            {
                "date": cursor.isoformat(),
                "label": cursor.strftime("%d %b"),
                "minutes": mins,
                "hours": round(mins / 60.0, 2),
            }
        )
        cursor += timedelta(days=1)

    today_hours = round(int(today_min or 0) / 60.0, 2)
    pct = round((today_hours / daily_target_hours) * 100.0, 1) if daily_target_hours > 0 else 0.0

    return {
        "daily_target_hours": daily_target_hours,
        "today_hours": today_hours,
        "today_minutes": int(today_min or 0),
        "today_target_progress_pct": min(pct, 100.0),
        "week_hours": round(int(week_min or 0) / 60.0, 2),
        "month_hours": round(int(month_min or 0) / 60.0, 2),
        "year_hours": round(int(year_min or 0) / 60.0, 2),
        "total_sessions": int(total_sessions),
        "category_breakdown": category_breakdown,
        "recent_daily_totals": recent_daily_totals,
    }


@router.post("", response_model=StudySessionOut, status_code=status.HTTP_201_CREATED)
def create_study_session(payload: StudySessionCreate, db: Session = Depends(get_db)):
    started = payload.started_at.replace(tzinfo=None)
    ended = payload.ended_at.replace(tzinfo=None)
    duration = _calc_duration_minutes(started, ended)

    plan = db.execute(
        select(DailyPlan).where(DailyPlan.plan_date == payload.session_date)
    ).scalar_one_or_none()

    session = StudySession(
        session_date=payload.session_date,
        daily_plan_id=plan.id if plan else None,
        category=payload.category,
        title=payload.title,
        started_at=started,
        ended_at=ended,
        duration_minutes=duration,
        notes=payload.notes,
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # IMPORTANT: Recording study hours updates attendance study_minutes ONLY — never auto-completes tasks!
    recalculate_attendance_for_date(db, payload.session_date, commit=True)
    return session


@router.patch("/{session_id}", response_model=StudySessionOut)
def update_study_session(
    session_id: int,
    payload: StudySessionUpdate,
    db: Session = Depends(get_db),
):
    sess = db.get(StudySession, session_id)
    if not sess:
        raise HTTPException(status_code=404, detail="Study session not found")

    old_date = sess.session_date
    data = payload.model_dump(exclude_unset=True)
    if "started_at" in data and data["started_at"] is not None:
        data["started_at"] = data["started_at"].replace(tzinfo=None)
    if "ended_at" in data and data["ended_at"] is not None:
        data["ended_at"] = data["ended_at"].replace(tzinfo=None)

    for field, val in data.items():
        setattr(sess, field, val)

    sess.duration_minutes = _calc_duration_minutes(sess.started_at, sess.ended_at)
    db.commit()
    db.refresh(sess)

    recalculate_attendance_for_date(db, old_date, commit=True)
    if sess.session_date != old_date:
        recalculate_attendance_for_date(db, sess.session_date, commit=True)
    return sess


@router.delete("/{session_id}", response_model=MessageResponse)
def delete_study_session(session_id: int, db: Session = Depends(get_db)):
    sess = db.get(StudySession, session_id)
    if not sess:
        raise HTTPException(status_code=404, detail="Study session not found")
    s_date = sess.session_date
    db.delete(sess)
    db.commit()
    recalculate_attendance_for_date(db, s_date, commit=True)
    return MessageResponse(message="Study session deleted")
