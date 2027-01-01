"""Roadmap queries, progress computation, and status synchronization."""

from datetime import date
from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.timezone import now_ist
from app.models.roadmap import RoadmapPhase, RoadmapTopic, RoadmapWeek
from app.models.study import StudySession


def sync_phase_and_week_status(db: Session, phase_id: int) -> None:
    """Keep phase and week status aligned with topic completion percentages."""
    phase = db.execute(
        select(RoadmapPhase)
        .options(selectinload(RoadmapPhase.topics), selectinload(RoadmapPhase.weeks).selectinload(RoadmapWeek.topics))
        .where(RoadmapPhase.id == phase_id)
    ).scalar_one_or_none()
    if not phase:
        return

    for week in phase.weeks:
        if week.topics:
            done = sum(1 for t in week.topics if t.is_completed)
            if done == len(week.topics):
                week.status = "Completed"
            elif done > 0:
                week.status = "In Progress"
            else:
                week.status = "Not Started"

    if phase.topics:
        done = sum(1 for t in phase.topics if t.is_completed)
        if done == len(phase.topics):
            phase.status = "Completed"
        elif done > 0:
            phase.status = "In Progress"
        else:
            phase.status = "Not Started"


def serialize_phase(phase: RoadmapPhase, study_minutes_for_month: int = 0) -> dict:
    """Build enriched RoadmapPhaseOut dict with progress calculations."""
    topics = sorted(phase.topics, key=lambda t: (t.order_index, t.id))
    weeks = sorted(phase.weeks, key=lambda w: w.week_number)

    total_topics = len(topics)
    completed_topics = sum(1 for t in topics if t.is_completed)
    pct = round((completed_topics / total_topics) * 100.0, 2) if total_topics else 0.0
    milestones = [t for t in topics if t.is_milestone]

    weeks_out = []
    for week in weeks:
        w_topics = sorted(week.topics, key=lambda t: (t.order_index, t.id))
        w_total = len(w_topics)
        w_done = sum(1 for t in w_topics if t.is_completed)
        w_pct = round((w_done / w_total) * 100.0, 2) if w_total else 0.0
        weeks_out.append(
            {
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
                "topics": w_topics,
                "completed_topics": w_done,
                "total_topics": w_total,
                "progress_percentage": w_pct,
            }
        )

    return {
        "id": phase.id,
        "year": phase.year,
        "month_number": phase.month_number,
        "title": phase.title,
        "subtitle": phase.subtitle,
        "description": phase.description,
        "status": phase.status,
        "target_hours": phase.target_hours,
        "order_index": phase.order_index,
        "accent_color": phase.accent_color,
        "total_topics": total_topics,
        "completed_topics": completed_topics,
        "progress_percentage": pct,
        "milestones_total": len(milestones),
        "milestones_completed": sum(1 for m in milestones if m.is_completed),
        "study_hours_logged": round(study_minutes_for_month / 60.0, 2),
        "weeks": weeks_out,
        "topics": topics,
    }


def get_full_roadmap(db: Session, year: int = 2027) -> List[dict]:
    """Return all 12 phases with nested weeks, topics, and logged study hours."""
    phases = db.execute(
        select(RoadmapPhase)
        .options(
            selectinload(RoadmapPhase.topics),
            selectinload(RoadmapPhase.weeks).selectinload(RoadmapWeek.topics),
        )
        .where(RoadmapPhase.year == year)
        .order_by(RoadmapPhase.month_number)
    ).scalars().all()

    study_rows = db.execute(
        select(
            func.strftime("%m", StudySession.session_date),
            func.coalesce(func.sum(StudySession.duration_minutes), 0),
        )
        .where(StudySession.session_date.between(date(year, 1, 1), date(year, 12, 31)))
        .group_by(func.strftime("%m", StudySession.session_date))
    ).all()
    minutes_by_month = {int(row[0]): int(row[1]) for row in study_rows if row[0]}

    return [serialize_phase(p, minutes_by_month.get(p.month_number, 0)) for p in phases]


def get_overall_roadmap_progress(db: Session, year: int = 2027) -> tuple[int, int, float]:
    """Return (completed_topics, total_topics, percentage)."""
    total = db.execute(
        select(func.count(RoadmapTopic.id))
        .join(RoadmapPhase, RoadmapTopic.phase_id == RoadmapPhase.id)
        .where(RoadmapPhase.year == year)
    ).scalar_one()
    completed = db.execute(
        select(func.count(RoadmapTopic.id))
        .join(RoadmapPhase, RoadmapTopic.phase_id == RoadmapPhase.id)
        .where(RoadmapPhase.year == year, RoadmapTopic.is_completed.is_(True))
    ).scalar_one()
    pct = round((completed / total) * 100.0, 2) if total else 0.0
    return int(completed), int(total), pct


def mark_topic_completion(topic: RoadmapTopic, is_completed: bool) -> None:
    """Update completion state preserving existing timestamp unless cleared."""
    if is_completed:
        if not topic.is_completed:
            topic.is_completed = True
            if topic.completed_at is None:
                topic.completed_at = now_ist()
    else:
        topic.is_completed = False
        topic.completed_at = None
