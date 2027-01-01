import calendar
from datetime import date
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.constants import ROADMAP_STATUSES
from app.core.timezone import today_ist
from app.database.session import get_db
from app.models.daily import DailyPlan
from app.models.review import MonthlyReview, WeeklyReview
from app.models.roadmap import RoadmapPhase, RoadmapTopic, RoadmapWeek
from app.schemas.common import MessageResponse
from app.schemas.roadmap import (
    RoadmapPhaseOut,
    RoadmapPhaseSwapRequest,
    RoadmapPhaseUpdate,
    RoadmapTopicBulkCreate,
    RoadmapTopicCreate,
    RoadmapTopicOut,
    RoadmapTopicUpdate,
    RoadmapWeekOut,
    RoadmapWeekUpdate,
)
from app.services.roadmap_service import (
    get_full_roadmap,
    get_overall_roadmap_progress,
    mark_topic_completion,
    serialize_phase,
    sync_phase_and_week_status,
)

router = APIRouter(prefix="/api/roadmap", tags=["Roadmap"])


@router.get("")
def read_roadmap(year: int = 2027, db: Session = Depends(get_db)):
    phases = get_full_roadmap(db, year=year)
    completed, total, pct = get_overall_roadmap_progress(db, year=year)
    return {
        "year": year,
        "completed_topics": completed,
        "total_topics": total,
        "overall_percentage": pct,
        "phases": phases,
    }


@router.get("/phases/{month_number}", response_model=RoadmapPhaseOut)
def read_phase(month_number: int, year: int = 2027, db: Session = Depends(get_db)):
    phase = db.execute(
        select(RoadmapPhase)
        .options(
            selectinload(RoadmapPhase.topics),
            selectinload(RoadmapPhase.weeks).selectinload(RoadmapWeek.topics),
        )
        .where(RoadmapPhase.year == year, RoadmapPhase.month_number == month_number)
    ).scalar_one_or_none()
    if not phase:
        raise HTTPException(status_code=404, detail="Roadmap phase not found")
    return serialize_phase(phase)


@router.post("/phases/swap", response_model=MessageResponse)
def swap_phases(payload: RoadmapPhaseSwapRequest, db: Session = Depends(get_db)):
    """Swap two months' complete roadmap plans, topics, and reviews without touching calendar dates."""
    if payload.month_a == payload.month_b:
        raise HTTPException(status_code=422, detail="Choose two different months to swap")

    phase_a = db.execute(
        select(RoadmapPhase)
        .options(selectinload(RoadmapPhase.topics))
        .where(RoadmapPhase.year == payload.year, RoadmapPhase.month_number == payload.month_a)
    ).scalar_one_or_none()
    phase_b = db.execute(
        select(RoadmapPhase)
        .options(selectinload(RoadmapPhase.topics))
        .where(RoadmapPhase.year == payload.year, RoadmapPhase.month_number == payload.month_b)
    ).scalar_one_or_none()
    if not phase_a or not phase_b:
        raise HTTPException(status_code=404, detail="One or both roadmap months not found")

    # Swap phase metadata
    for field in ("title", "subtitle", "description", "status", "target_hours", "accent_color"):
        val_a = getattr(phase_a, field)
        val_b = getattr(phase_b, field)
        setattr(phase_a, field, val_b)
        setattr(phase_b, field, val_a)

    # Swap topics cleanly between phase_a and phase_b (detaching old month weeks)
    topics_a = list(phase_a.topics)
    topics_b = list(phase_b.topics)
    for t in topics_a:
        t.phase_id = phase_b.id
        t.week_id = None
    for t in topics_b:
        t.phase_id = phase_a.id
        t.week_id = None

    # Swap monthly review text fields so Monthly Goals matches 100%
    rev_a = db.execute(
        select(MonthlyReview).where(
            MonthlyReview.year == payload.year, MonthlyReview.month_number == payload.month_a
        )
    ).scalar_one_or_none()
    rev_b = db.execute(
        select(MonthlyReview).where(
            MonthlyReview.year == payload.year, MonthlyReview.month_number == payload.month_b
        )
    ).scalar_one_or_none()
    if rev_a and rev_b:
        for field in ("main_objectives", "wins", "challenges", "reflection", "rating"):
            va = getattr(rev_a, field)
            vb = getattr(rev_b, field)
            setattr(rev_a, field, vb)
            setattr(rev_b, field, va)
    elif rev_a and not rev_b:
        rev_a.main_objectives = phase_a.subtitle
    elif rev_b and not rev_a:
        rev_b.main_objectives = phase_b.subtitle

    db.flush()
    sync_phase_and_week_status(db, phase_a.id)
    sync_phase_and_week_status(db, phase_b.id)
    db.commit()

    return MessageResponse(
        message=(
            f"Swapped {calendar.month_name[payload.month_a]} and "
            f"{calendar.month_name[payload.month_b]} roadmap plans successfully."
        )
    )


@router.patch("/phases/{phase_id}", response_model=RoadmapPhaseOut)
def update_phase(phase_id: int, payload: RoadmapPhaseUpdate, db: Session = Depends(get_db)):
    phase = db.execute(
        select(RoadmapPhase)
        .options(
            selectinload(RoadmapPhase.topics),
            selectinload(RoadmapPhase.weeks).selectinload(RoadmapWeek.topics),
        )
        .where(RoadmapPhase.id == phase_id)
    ).scalar_one_or_none()
    if not phase:
        raise HTTPException(status_code=404, detail="Roadmap phase not found")

    data = payload.model_dump(exclude_unset=True)
    sync_review = data.pop("sync_review_objective", True)
    if "status" in data and data["status"] is not None and data["status"] not in ROADMAP_STATUSES:
        raise HTTPException(status_code=422, detail=f"status must be one of {ROADMAP_STATUSES}")

    for field, val in data.items():
        setattr(phase, field, val)

    # Two-way sync: keep MonthlyReview.main_objectives aligned with phase subtitle
    if sync_review and "subtitle" in data:
        review = db.execute(
            select(MonthlyReview).where(
                MonthlyReview.year == phase.year,
                MonthlyReview.month_number == phase.month_number,
            )
        ).scalar_one_or_none()
        if review is None:
            db.add(
                MonthlyReview(
                    year=phase.year,
                    month_number=phase.month_number,
                    phase_id=phase.id,
                    main_objectives=phase.subtitle,
                )
            )
        else:
            review.main_objectives = phase.subtitle

    db.commit()
    db.refresh(phase)
    return serialize_phase(phase)


@router.post("/phases/{phase_id}/topics/bulk", response_model=List[RoadmapTopicOut], status_code=status.HTTP_201_CREATED)
def bulk_create_topics(phase_id: int, payload: RoadmapTopicBulkCreate, db: Session = Depends(get_db)):
    """Add multiple syllabus topics at once (e.g., pasted from a Full Stack course outline)."""
    phase = db.get(RoadmapPhase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")
    if payload.week_id is not None:
        week = db.get(RoadmapWeek, payload.week_id)
        if not week or week.phase_id != phase_id:
            raise HTTPException(status_code=404, detail="Week not found in this phase")

    max_order = db.execute(
        select(func.coalesce(func.max(RoadmapTopic.order_index), 0)).where(
            RoadmapTopic.phase_id == phase_id
        )
    ).scalar_one()

    created: List[RoadmapTopic] = []
    idx = int(max_order)
    for raw_line in payload.lines:
        clean = raw_line.strip().lstrip("-•*").strip()
        if not clean:
            continue
        idx += 1
        topic = RoadmapTopic(
            phase_id=phase_id,
            week_id=payload.week_id,
            title=clean[:200],
            category=payload.category,
            estimated_hours=payload.estimated_hours,
            is_milestone=payload.is_milestone,
            order_index=idx,
            is_completed=False,
        )
        db.add(topic)
        created.append(topic)

    if not created:
        raise HTTPException(status_code=422, detail="No valid topic lines provided")

    db.flush()
    sync_phase_and_week_status(db, phase_id)
    db.commit()
    for t in created:
        db.refresh(t)
    return created


@router.delete("/phases/{phase_id}/topics", response_model=MessageResponse)
def clear_phase_topics(phase_id: int, db: Session = Depends(get_db)):
    """Remove all topics from a month so the user can enter a fresh custom syllabus."""
    phase = db.execute(
        select(RoadmapPhase)
        .options(selectinload(RoadmapPhase.topics))
        .where(RoadmapPhase.id == phase_id)
    ).scalar_one_or_none()
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    count = len(phase.topics)
    for t in list(phase.topics):
        db.delete(t)
    phase.status = "Not Started"
    db.flush()
    sync_phase_and_week_status(db, phase_id)
    db.commit()
    return MessageResponse(message=f"Cleared {count} topics from {phase.title}.")


@router.post("/phases/{phase_id}/apply-to-daily", response_model=MessageResponse)
def apply_phase_topics_to_future_daily_plans(phase_id: int, db: Session = Depends(get_db)):
    """Sync this month's phase topics into future uncompleted daily plan objectives.

    Safety guarantee: NEVER modifies past dates, completed tasks, or attendance records.
    """
    phase = db.execute(
        select(RoadmapPhase)
        .options(selectinload(RoadmapPhase.topics))
        .where(RoadmapPhase.id == phase_id)
    ).scalar_one_or_none()
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    today = today_ist()
    m_start = date(phase.year, phase.month_number, 1)
    m_end = date(phase.year, phase.month_number, calendar.monthrange(phase.year, phase.month_number)[1])
    effective_start = max(m_start, today)

    plans = db.execute(
        select(DailyPlan)
        .where(DailyPlan.plan_date.between(effective_start, m_end))
        .order_by(DailyPlan.plan_date)
    ).scalars().all()

    topics = sorted(phase.topics, key=lambda t: (t.order_index, t.id))
    updated = 0
    for idx, plan in enumerate(plans):
        if topics:
            focus = topics[idx % len(topics)].title
            plan.main_objective = f"{phase.title}: {focus}"[:255]
        else:
            plan.main_objective = f"{phase.title}"[:255]
        plan.phase_id = phase.id
        updated += 1

    db.commit()
    return MessageResponse(
        message=f"Synced {updated} daily plan objectives (starting {effective_start.isoformat()}) with '{phase.title}'."
    )


@router.patch("/weeks/{week_id}", response_model=RoadmapWeekOut)
def update_week(week_id: int, payload: RoadmapWeekUpdate, db: Session = Depends(get_db)):
    week = db.execute(
        select(RoadmapWeek)
        .options(selectinload(RoadmapWeek.topics))
        .where(RoadmapWeek.id == week_id)
    ).scalar_one_or_none()
    if not week:
        raise HTTPException(status_code=404, detail="Roadmap week not found")

    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] is not None and data["status"] not in ROADMAP_STATUSES:
        raise HTTPException(status_code=422, detail=f"status must be one of {ROADMAP_STATUSES}")

    for field, val in data.items():
        setattr(week, field, val)

    # Keep WeeklyReview.main_objective in sync when week objective is edited
    if "objective" in data:
        wr = db.execute(
            select(WeeklyReview).where(
                WeeklyReview.year == week.year,
                WeeklyReview.week_number == week.week_number,
            )
        ).scalar_one_or_none()
        if wr is not None:
            wr.main_objective = week.objective or ""

    db.commit()
    db.refresh(week)
    topics = sorted(week.topics, key=lambda t: (t.order_index, t.id))
    done = sum(1 for t in topics if t.is_completed)
    total = len(topics)
    return {
        "id": week.id,
        "phase_id": week.phase_id,
        "year": week.year,
        "week_number": week.week_number,
        "start_date": week.start_date,
        "end_date": week.end_date,
        "title": week.title,
        "objective": week.objective,
        "status": week.status,
        "order_index": week.order_index,
        "topics": topics,
        "completed_topics": done,
        "total_topics": total,
        "progress_percentage": round((done / total) * 100.0, 2) if total else 0.0,
    }


@router.post("/topics", response_model=RoadmapTopicOut, status_code=status.HTTP_201_CREATED)
def create_topic(payload: RoadmapTopicCreate, db: Session = Depends(get_db)):
    phase = db.get(RoadmapPhase, payload.phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")
    if payload.week_id is not None:
        week = db.get(RoadmapWeek, payload.week_id)
        if not week:
            raise HTTPException(status_code=404, detail="Week not found")

    data = payload.model_dump()
    if not data.get("order_index"):
        max_order = db.execute(
            select(func.coalesce(func.max(RoadmapTopic.order_index), 0)).where(
                RoadmapTopic.phase_id == payload.phase_id
            )
        ).scalar_one()
        data["order_index"] = int(max_order) + 1

    topic = RoadmapTopic(**data)
    db.add(topic)
    db.flush()
    sync_phase_and_week_status(db, payload.phase_id)
    db.commit()
    db.refresh(topic)
    return topic


@router.patch("/topics/{topic_id}", response_model=RoadmapTopicOut)
def update_topic(topic_id: int, payload: RoadmapTopicUpdate, db: Session = Depends(get_db)):
    topic = db.get(RoadmapTopic, topic_id)
    if not topic:
        raise HTTPException(status_code=404, detail="Roadmap topic not found")

    old_phase_id = topic.phase_id
    data = payload.model_dump(exclude_unset=True)

    if "phase_id" in data and data["phase_id"] is not None:
        new_phase = db.get(RoadmapPhase, data["phase_id"])
        if not new_phase:
            raise HTTPException(status_code=404, detail="Target phase not found")
        if data["phase_id"] != old_phase_id and "week_id" not in data:
            topic.week_id = None

    if "week_id" in data and data["week_id"] is not None:
        week = db.get(RoadmapWeek, data["week_id"])
        if not week:
            raise HTTPException(status_code=404, detail="Target week not found")

    if "is_completed" in data:
        mark_topic_completion(topic, bool(data.pop("is_completed")))
    for field, val in data.items():
        setattr(topic, field, val)

    db.flush()
    sync_phase_and_week_status(db, old_phase_id)
    if topic.phase_id != old_phase_id:
        sync_phase_and_week_status(db, topic.phase_id)
    db.commit()
    db.refresh(topic)
    return topic


@router.delete("/topics/{topic_id}", response_model=MessageResponse)
def delete_topic(topic_id: int, db: Session = Depends(get_db)):
    topic = db.get(RoadmapTopic, topic_id)
    if not topic:
        raise HTTPException(status_code=404, detail="Roadmap topic not found")
    phase_id = topic.phase_id
    db.delete(topic)
    db.flush()
    sync_phase_and_week_status(db, phase_id)
    db.commit()
    return MessageResponse(message="Roadmap topic deleted")
