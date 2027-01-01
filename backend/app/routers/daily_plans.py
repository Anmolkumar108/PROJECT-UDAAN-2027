from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.timezone import day_of_year_2027, today_ist, week_number_for_date
from app.database.session import get_db
from app.models.daily import DailyPlan
from app.models.roadmap import RoadmapPhase, RoadmapWeek
from app.schemas.daily import DailyPlanOut, DailyPlanUpdate
from app.services.attendance_service import recalculate_attendance_for_date
from app.services.dashboard_service import build_daily_plan_dict

router = APIRouter(prefix="/api/daily-plans", tags=["Daily Plans"])


def _get_or_create_plan(db: Session, plan_date: date) -> DailyPlan:
    plan = db.execute(
        select(DailyPlan)
        .options(
            selectinload(DailyPlan.tasks),
            selectinload(DailyPlan.phase),
            selectinload(DailyPlan.week),
        )
        .where(DailyPlan.plan_date == plan_date)
    ).scalar_one_or_none()
    if plan is not None:
        return plan

    phase = db.execute(
        select(RoadmapPhase).where(
            RoadmapPhase.year == plan_date.year,
            RoadmapPhase.month_number == plan_date.month,
        )
    ).scalar_one_or_none()
    wk_num = week_number_for_date(plan_date, plan_date.year) if plan_date.year == 2027 else 1
    week = db.execute(
        select(RoadmapWeek).where(
            RoadmapWeek.year == plan_date.year,
            RoadmapWeek.week_number == wk_num,
        )
    ).scalar_one_or_none()

    plan = DailyPlan(
        plan_date=plan_date,
        day_number=day_of_year_2027(plan_date),
        phase_id=phase.id if phase else None,
        week_id=week.id if week else None,
        main_objective="",
        target_hours=6.0,
    )
    db.add(plan)
    db.commit()
    recalculate_attendance_for_date(db, plan_date, commit=True)
    return db.execute(
        select(DailyPlan)
        .options(
            selectinload(DailyPlan.tasks),
            selectinload(DailyPlan.phase),
            selectinload(DailyPlan.week),
        )
        .where(DailyPlan.plan_date == plan_date)
    ).scalar_one()


@router.get("")
def list_daily_plans(
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    month: Optional[int] = Query(default=None, ge=1, le=12),
    db: Session = Depends(get_db),
):
    stmt = select(DailyPlan).options(
        selectinload(DailyPlan.tasks),
        selectinload(DailyPlan.phase),
        selectinload(DailyPlan.week),
    )
    if date_from and date_to:
        stmt = stmt.where(DailyPlan.plan_date.between(date_from, date_to))
    elif month is not None:
        start = date(2027, month, 1)
        if month == 12:
            stmt = stmt.where(DailyPlan.plan_date.between(start, date(2027, 12, 31)))
        else:
            end = date(2027, month + 1, 1)
            stmt = stmt.where(DailyPlan.plan_date >= start, DailyPlan.plan_date < end)
    else:
        today = today_ist()
        stmt = stmt.where(DailyPlan.plan_date.between(date(2027, 1, 1), date(2027, 1, 31)))

    plans = db.execute(stmt.order_by(DailyPlan.plan_date)).scalars().all()
    return [build_daily_plan_dict(db, p) for p in plans]


@router.get("/{plan_date}", response_model=DailyPlanOut)
def read_daily_plan(plan_date: date, db: Session = Depends(get_db)):
    plan = _get_or_create_plan(db, plan_date)
    recalculate_attendance_for_date(db, plan_date, commit=True)
    return build_daily_plan_dict(db, plan)


@router.put("/{plan_date}", response_model=DailyPlanOut)
@router.patch("/{plan_date}", response_model=DailyPlanOut)
def update_daily_plan(
    plan_date: date,
    payload: DailyPlanUpdate,
    db: Session = Depends(get_db),
):
    plan = _get_or_create_plan(db, plan_date)
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(plan, field, val)
    db.commit()
    recalculate_attendance_for_date(db, plan_date, commit=True)
    db.refresh(plan)
    return build_daily_plan_dict(db, plan)
