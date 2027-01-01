from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.timezone import now_ist
from app.database.session import get_db
from app.models.daily import DailyPlan, DailyTask
from app.routers.daily_plans import _get_or_create_plan
from app.schemas.common import MessageResponse
from app.schemas.daily import DailyTaskCreate, DailyTaskOut, DailyTaskUpdate
from app.services.attendance_service import recalculate_attendance_for_date

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


def _task_to_out(task: DailyTask, plan_date: Optional[date] = None) -> dict:
    return {
        "id": task.id,
        "daily_plan_id": task.daily_plan_id,
        "title": task.title,
        "description": task.description,
        "category": task.category,
        "priority": task.priority,
        "is_required": task.is_required,
        "is_completed": task.is_completed,
        "completed_at": task.completed_at,
        "estimated_minutes": task.estimated_minutes,
        "actual_minutes": task.actual_minutes,
        "notes": task.notes,
        "order_index": task.order_index,
        "plan_date": plan_date or (task.daily_plan.plan_date if task.daily_plan else None),
    }


@router.get("", response_model=List[DailyTaskOut])
def search_tasks(
    q: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    is_completed: Optional[bool] = Query(default=None),
    is_required: Optional[bool] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    stmt = select(DailyTask, DailyPlan.plan_date).join(
        DailyPlan, DailyTask.daily_plan_id == DailyPlan.id
    )
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                DailyTask.title.ilike(pattern),
                DailyTask.notes.ilike(pattern),
                DailyTask.description.ilike(pattern),
            )
        )
    if category:
        stmt = stmt.where(DailyTask.category == category)
    if is_completed is not None:
        stmt = stmt.where(DailyTask.is_completed.is_(is_completed))
    if is_required is not None:
        stmt = stmt.where(DailyTask.is_required.is_(is_required))
    if date_from:
        stmt = stmt.where(DailyPlan.plan_date >= date_from)
    if date_to:
        stmt = stmt.where(DailyPlan.plan_date <= date_to)

    rows = db.execute(
        stmt.order_by(DailyPlan.plan_date, DailyTask.order_index, DailyTask.id).limit(limit)
    ).all()
    return [_task_to_out(task, pdate) for task, pdate in rows]


@router.post("", response_model=DailyTaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: DailyTaskCreate, db: Session = Depends(get_db)):
    if payload.daily_plan_id is not None:
        plan = db.get(DailyPlan, payload.daily_plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail="Daily plan not found")
    elif payload.plan_date is not None:
        plan = _get_or_create_plan(db, payload.plan_date)
    else:
        raise HTTPException(
            status_code=422, detail="Either plan_date or daily_plan_id is required"
        )

    max_order = db.execute(
        select(func.coalesce(func.max(DailyTask.order_index), 0)).where(
            DailyTask.daily_plan_id == plan.id
        )
    ).scalar_one()

    task_data = payload.model_dump(exclude={"plan_date", "daily_plan_id"})
    if not task_data.get("order_index"):
        task_data["order_index"] = int(max_order) + 1

    task = DailyTask(
        daily_plan_id=plan.id,
        is_completed=False,
        completed_at=None,
        **task_data,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Immediately recalculate attendance for that date
    recalculate_attendance_for_date(db, plan.plan_date, commit=True)
    return _task_to_out(task, plan.plan_date)


@router.get("/{task_id}", response_model=DailyTaskOut)
def read_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(DailyTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    plan = db.get(DailyPlan, task.daily_plan_id)
    return _task_to_out(task, plan.plan_date if plan else None)


@router.patch("/{task_id}", response_model=DailyTaskOut)
def update_task(task_id: int, payload: DailyTaskUpdate, db: Session = Depends(get_db)):
    task = db.get(DailyTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    plan = db.get(DailyPlan, task.daily_plan_id)

    data = payload.model_dump(exclude_unset=True)
    if "is_completed" in data:
        new_state = bool(data.pop("is_completed"))
        if new_state:
            if not task.is_completed:
                task.is_completed = True
                # Preserve historical completion timestamp if already set
                if task.completed_at is None:
                    task.completed_at = now_ist()
        else:
            task.is_completed = False
            task.completed_at = None

    for field, val in data.items():
        setattr(task, field, val)

    db.commit()
    db.refresh(task)

    if plan:
        recalculate_attendance_for_date(db, plan.plan_date, commit=True)
    return _task_to_out(task, plan.plan_date if plan else None)


@router.post("/{task_id}/toggle", response_model=DailyTaskOut)
def toggle_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(DailyTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    plan = db.get(DailyPlan, task.daily_plan_id)

    if task.is_completed:
        task.is_completed = False
        task.completed_at = None
    else:
        task.is_completed = True
        if task.completed_at is None:
            task.completed_at = now_ist()

    db.commit()
    db.refresh(task)

    if plan:
        recalculate_attendance_for_date(db, plan.plan_date, commit=True)
    return _task_to_out(task, plan.plan_date if plan else None)


@router.delete("/{task_id}", response_model=MessageResponse)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(DailyTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    plan = db.get(DailyPlan, task.daily_plan_id)
    plan_date = plan.plan_date if plan else None

    db.delete(task)
    db.commit()

    if plan_date:
        recalculate_attendance_for_date(db, plan_date, commit=True)
    return MessageResponse(message="Task deleted successfully")
