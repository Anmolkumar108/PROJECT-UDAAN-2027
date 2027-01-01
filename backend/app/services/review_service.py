"""Weekly planner and monthly goals report services."""

import calendar
import json
from datetime import date, timedelta
from typing import List

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.timezone import today_ist, week_date_range
from app.models.attendance import AttendanceRecord
from app.models.daily import DailyPlan
from app.models.review import MonthlyReview, WeeklyReview
from app.models.roadmap import RoadmapPhase, RoadmapWeek
from app.models.study import StudySession
from app.services.attendance_service import compute_attendance_metrics, sync_attendance_for_year


def get_weekly_report(db: Session, week_number: int, year: int = 2027) -> dict:
    """Build complete 7-day (8-day for week 52) planner & performance report."""
    sync_attendance_for_year(db, year=year)
    start_date, end_date = week_date_range(week_number, year)

    roadmap_week = db.execute(
        select(RoadmapWeek)
        .options(selectinload(RoadmapWeek.phase))
        .where(RoadmapWeek.year == year, RoadmapWeek.week_number == week_number)
    ).scalar_one_or_none()

    review = db.execute(
        select(WeeklyReview).where(
            WeeklyReview.year == year, WeeklyReview.week_number == week_number
        )
    ).scalar_one_or_none()

    if review is None:
        review = WeeklyReview(
            year=year,
            week_number=week_number,
            week_id=roadmap_week.id if roadmap_week else None,
            start_date=start_date,
            end_date=end_date,
            main_objective=roadmap_week.objective if roadmap_week and roadmap_week.objective else "",
            targets_json="[]",
        )
        db.add(review)
        db.commit()
        db.refresh(review)

    plans = db.execute(
        select(DailyPlan)
        .options(selectinload(DailyPlan.tasks))
        .where(DailyPlan.plan_date.between(start_date, end_date))
        .order_by(DailyPlan.plan_date)
    ).scalars().all()
    plan_by_date = {p.plan_date: p for p in plans}

    att_records = db.execute(
        select(AttendanceRecord)
        .where(AttendanceRecord.record_date.between(start_date, end_date))
        .order_by(AttendanceRecord.record_date)
    ).scalars().all()
    att_by_date = {r.record_date: r for r in att_records}

    study_rows = db.execute(
        select(
            StudySession.session_date,
            func.coalesce(func.sum(StudySession.duration_minutes), 0),
        )
        .where(StudySession.session_date.between(start_date, end_date))
        .group_by(StudySession.session_date)
    ).all()
    study_by_date = {row[0]: int(row[1]) for row in study_rows}

    days: List[dict] = []
    total_tasks = 0
    completed_tasks = 0
    req_total = 0
    req_completed = 0
    total_study_min = 0

    cursor = start_date
    while cursor <= end_date:
        plan = plan_by_date.get(cursor)
        att = att_by_date.get(cursor)
        s_min = study_by_date.get(cursor, 0)
        total_study_min += s_min

        tasks = list(plan.tasks) if plan else []
        d_total = len(tasks)
        d_done = sum(1 for t in tasks if t.is_completed)
        d_req_total = sum(1 for t in tasks if t.is_required)
        d_req_done = sum(1 for t in tasks if t.is_required and t.is_completed)
        total_tasks += d_total
        completed_tasks += d_done
        req_total += d_req_total
        req_completed += d_req_done

        pct = round((d_req_done / d_req_total) * 100.0, 2) if d_req_total else (
            round((d_done / d_total) * 100.0, 2) if d_total else 0.0
        )

        days.append(
            {
                "plan_date": cursor,
                "day_name": cursor.strftime("%a"),
                "day_number": plan.day_number if plan else (cursor - date(year, 1, 1)).days + 1,
                "main_objective": plan.main_objective if plan else "",
                "attendance_status": att.status if att else ("UPCOMING" if cursor > today_ist() else "PENDING"),
                "total_tasks": d_total,
                "completed_tasks": d_done,
                "required_total": d_req_total,
                "required_completed": d_req_done,
                "completion_percentage": pct,
                "study_hours": round(s_min / 60.0, 2),
            }
        )
        cursor += timedelta(days=1)

    metrics = compute_attendance_metrics(att_records)
    try:
        targets = json.loads(review.targets_json or "[]")
        if not isinstance(targets, list):
            targets = []
    except json.JSONDecodeError:
        targets = []

    return {
        "year": year,
        "week_number": week_number,
        "phase_id": roadmap_week.phase_id if roadmap_week else None,
        "phase_title": roadmap_week.phase.title if roadmap_week and roadmap_week.phase else None,
        "start_date": start_date,
        "end_date": end_date,
        "week_title": roadmap_week.title if roadmap_week else f"Week {week_number}",
        "main_objective": review.main_objective or (roadmap_week.objective if roadmap_week else ""),
        "targets": targets,
        "wins": review.wins,
        "challenges": review.challenges,
        "reflection": review.reflection,
        "rating": review.rating,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": max(total_tasks - completed_tasks, 0),
        "required_total": req_total,
        "required_completed": req_completed,
        "completion_percentage": round((completed_tasks / total_tasks) * 100.0, 2) if total_tasks else 0.0,
        "study_hours": round(total_study_min / 60.0, 2),
        "attendance_percentage": metrics["attendance_percentage"],
        "present_days": metrics["present_days"],
        "partial_days": metrics["partial_days"],
        "absent_days": metrics["absent_days"],
        "days": days,
    }


def get_monthly_report(db: Session, month_number: int, year: int = 2027) -> dict:
    """Build complete monthly goal, milestone, study hours & attendance report."""
    sync_attendance_for_year(db, year=year)

    phase = db.execute(
        select(RoadmapPhase)
        .options(selectinload(RoadmapPhase.topics))
        .where(RoadmapPhase.year == year, RoadmapPhase.month_number == month_number)
    ).scalar_one_or_none()
    if phase is None:
        raise ValueError(f"Month {month_number} phase not found for {year}")

    review = db.execute(
        select(MonthlyReview).where(
            MonthlyReview.year == year, MonthlyReview.month_number == month_number
        )
    ).scalar_one_or_none()
    if review is None:
        review = MonthlyReview(
            year=year,
            month_number=month_number,
            phase_id=phase.id,
            main_objectives=phase.subtitle,
        )
        db.add(review)
        db.commit()
        db.refresh(review)

    month_start = date(year, month_number, 1)
    last_day = calendar.monthrange(year, month_number)[1]
    month_end = date(year, month_number, last_day)

    att_records = db.execute(
        select(AttendanceRecord)
        .where(AttendanceRecord.record_date.between(month_start, month_end))
        .order_by(AttendanceRecord.record_date)
    ).scalars().all()
    att_metrics = compute_attendance_metrics(att_records)

    study_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date.between(month_start, month_end)
        )
    ).scalar_one()

    plans = db.execute(
        select(DailyPlan)
        .options(selectinload(DailyPlan.tasks))
        .where(DailyPlan.plan_date.between(month_start, month_end))
    ).scalars().all()
    tasks_total = sum(len(p.tasks) for p in plans)
    tasks_done = sum(sum(1 for t in p.tasks if t.is_completed) for p in plans)

    sorted_topics = sorted(phase.topics, key=lambda t: (t.order_index, t.id))
    topic_dicts = [
        {
            "id": t.id,
            "phase_id": t.phase_id,
            "title": t.title,
            "description": t.description,
            "category": t.category,
            "is_completed": t.is_completed,
            "completed_at": t.completed_at.isoformat() if t.completed_at else None,
            "is_milestone": t.is_milestone,
            "estimated_hours": t.estimated_hours,
            "week_id": t.week_id,
            "order_index": t.order_index,
        }
        for t in sorted_topics
    ]
    milestones = [t for t in topic_dicts if t["is_milestone"]]
    t_total = len(topic_dicts)
    t_done = sum(1 for t in topic_dicts if t["is_completed"])

    return {
        "year": year,
        "month_number": month_number,
        "month_name": calendar.month_name[month_number],
        "phase_id": phase.id,
        "title": phase.title,
        "subtitle": phase.subtitle,
        "description": phase.description,
        "status": phase.status,
        "target_hours": phase.target_hours,
        "accent_color": phase.accent_color,
        "main_objectives": review.main_objectives,
        "wins": review.wins,
        "challenges": review.challenges,
        "reflection": review.reflection,
        "rating": review.rating,
        "total_topics": t_total,
        "completed_topics": t_done,
        "topic_completion_percentage": round((t_done / t_total) * 100.0, 2) if t_total else 0.0,
        "milestones": milestones,
        "topics": topic_dicts,
        "study_hours": round(int(study_min or 0) / 60.0, 2),
        "attendance_percentage": att_metrics["attendance_percentage"],
        "present_days": att_metrics["present_days"],
        "partial_days": att_metrics["partial_days"],
        "absent_days": att_metrics["absent_days"],
        "eligible_days": att_metrics["eligible_days"],
        "tasks_completed": tasks_done,
        "tasks_total": tasks_total,
    }
