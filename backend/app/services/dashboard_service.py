"""Dashboard aggregation service pulling 100% live metrics from SQLite."""

from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.constants import MOTIVATIONAL_QUOTES
from app.core.timezone import (
    day_of_year_2027,
    days_remaining_in_2027,
    now_ist,
    to_ist_iso,
    today_ist,
    week_date_range,
    week_number_for_date,
)
from app.models.attendance import AttendanceRecord
from app.models.daily import DailyPlan, DailyTask
from app.models.project import Project
from app.models.roadmap import RoadmapPhase, RoadmapTopic
from app.models.settings import AppSettings
from app.models.study import StudySession
from app.services.attendance_service import compute_attendance_metrics, sync_attendance_for_year
from app.services.roadmap_service import get_overall_roadmap_progress


def get_setting_value(db: Session, key: str, default: str = "") -> str:
    row = db.execute(select(AppSettings.value).where(AppSettings.key == key)).scalar_one_or_none()
    return row if row is not None else default


def build_daily_plan_dict(db: Session, plan: DailyPlan) -> dict:
    """Serialize DailyPlan with live progress, attendance, and study hours."""
    tasks = sorted(plan.tasks, key=lambda t: (t.order_index, t.id))
    total = len(tasks)
    completed = sum(1 for t in tasks if t.is_completed)
    req_tasks = [t for t in tasks if t.is_required]
    req_total = len(req_tasks)
    req_done = sum(1 for t in req_tasks if t.is_completed)
    progress = round((req_done / req_total) * 100.0, 2) if req_total > 0 else (
        round((completed / total) * 100.0, 2) if total > 0 else 0.0
    )

    study_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date == plan.plan_date
        )
    ).scalar_one()

    att = db.execute(
        select(AttendanceRecord).where(AttendanceRecord.record_date == plan.plan_date)
    ).scalar_one_or_none()

    tasks_out = [
        {
            "id": t.id,
            "daily_plan_id": t.daily_plan_id,
            "title": t.title,
            "description": t.description,
            "category": t.category,
            "priority": t.priority,
            "is_required": t.is_required,
            "is_completed": t.is_completed,
            "completed_at": t.completed_at,
            "estimated_minutes": t.estimated_minutes,
            "actual_minutes": t.actual_minutes,
            "notes": t.notes,
            "order_index": t.order_index,
            "plan_date": plan.plan_date,
        }
        for t in tasks
    ]

    att_out = None
    if att is not None:
        att_out = {
            "status": att.status,
            "required_total": att.required_total,
            "required_completed": att.required_completed,
            "optional_total": att.optional_total,
            "optional_completed": att.optional_completed,
            "completion_percentage": att.completion_percentage,
            "study_minutes": att.study_minutes,
            "first_completed_at": att.first_completed_at,
            "last_completed_at": att.last_completed_at,
            "last_calculated_at": att.last_calculated_at,
        }

    return {
        "id": plan.id,
        "plan_date": plan.plan_date,
        "day_number": plan.day_number,
        "phase_id": plan.phase_id,
        "phase_title": plan.phase.title if plan.phase else None,
        "week_id": plan.week_id,
        "week_number": plan.week.week_number if plan.week else None,
        "week_title": plan.week.title if plan.week else None,
        "main_objective": plan.main_objective,
        "notes": plan.notes,
        "reflection": plan.reflection,
        "mood": plan.mood,
        "target_hours": plan.target_hours,
        "tasks": tasks_out,
        "completed_tasks_count": completed,
        "total_tasks_count": total,
        "required_completed_count": req_done,
        "required_total_count": req_total,
        "progress_percentage": progress,
        "study_hours_logged": round(int(study_min or 0) / 60.0, 2),
        "attendance": att_out,
    }


def get_dashboard_data(db: Session, ref_date: date | None = None) -> dict:
    """Compute complete real-DB dashboard response."""
    today = ref_date or today_ist()
    # Clamp mission display date inside 2027 if system clock is outside 2027
    mission_date = today
    if mission_date < date(2027, 1, 1):
        mission_date = date(2027, 1, 1)
    elif mission_date > date(2027, 12, 31):
        mission_date = date(2027, 12, 31)

    sync_attendance_for_year(db, year=2027, reference_today=today)

    owner_name = get_setting_value(db, "owner_name", "Developer")
    tagline = get_setting_value(db, "tagline", "365 Days. One Mission. One Transformation.")
    target_hours = float(get_setting_value(db, "daily_study_target_hours", "6.0") or 6.0)

    # Attendance metrics
    all_att = db.execute(
        select(AttendanceRecord)
        .where(AttendanceRecord.record_date.between(date(2027, 1, 1), date(2027, 12, 31)))
        .order_by(AttendanceRecord.record_date)
    ).scalars().all()
    att_metrics = compute_attendance_metrics(all_att, reference_today=today)

    # Study hours
    total_study_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date.between(date(2027, 1, 1), date(2027, 12, 31))
        )
    ).scalar_one()
    today_study_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date == mission_date
        )
    ).scalar_one()

    # Overall roadmap completion
    rm_done, rm_total, rm_pct = get_overall_roadmap_progress(db, year=2027)

    # Today's plan
    today_plan = db.execute(
        select(DailyPlan)
        .options(
            selectinload(DailyPlan.tasks),
            selectinload(DailyPlan.phase),
            selectinload(DailyPlan.week),
        )
        .where(DailyPlan.plan_date == mission_date)
    ).scalar_one_or_none()
    if today_plan is None:
        # Create minimal plan shell without auto-completing anything
        today_plan = DailyPlan(
            plan_date=mission_date,
            day_number=day_of_year_2027(mission_date),
            main_objective="Set today's main objective",
            target_hours=target_hours,
        )
        db.add(today_plan)
        db.commit()
        db.refresh(today_plan)

    today_plan_dict = build_daily_plan_dict(db, today_plan)

    # Current learning phase
    current_phase_obj = db.execute(
        select(RoadmapPhase)
        .options(selectinload(RoadmapPhase.topics))
        .where(RoadmapPhase.year == 2027, RoadmapPhase.month_number == mission_date.month)
    ).scalar_one_or_none()
    current_phase = None
    if current_phase_obj:
        p_total = len(current_phase_obj.topics)
        p_done = sum(1 for t in current_phase_obj.topics if t.is_completed)
        current_phase = {
            "id": current_phase_obj.id,
            "month_number": current_phase_obj.month_number,
            "title": current_phase_obj.title,
            "subtitle": current_phase_obj.subtitle,
            "status": current_phase_obj.status,
            "completed_topics": p_done,
            "total_topics": p_total,
            "progress_percentage": round((p_done / p_total) * 100.0, 2) if p_total else 0.0,
            "target_hours": current_phase_obj.target_hours,
            "accent_color": current_phase_obj.accent_color,
        }

    # Monthly progress
    month_start = date(2027, mission_date.month, 1)
    next_month = date(2028, 1, 1) if mission_date.month == 12 else date(2027, mission_date.month + 1, 1)
    month_end = next_month - timedelta(days=1)
    month_att = [r for r in all_att if month_start <= r.record_date <= month_end]
    m_metrics = compute_attendance_metrics(month_att, reference_today=today)
    month_study_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date.between(month_start, month_end)
        )
    ).scalar_one()

    monthly_progress = {
        "month_number": mission_date.month,
        "month_name": mission_date.strftime("%B"),
        "topic_completion_percentage": current_phase["progress_percentage"] if current_phase else 0.0,
        "completed_topics": current_phase["completed_topics"] if current_phase else 0,
        "total_topics": current_phase["total_topics"] if current_phase else 0,
        "attendance_percentage": m_metrics["attendance_percentage"],
        "present_days": m_metrics["present_days"],
        "partial_days": m_metrics["partial_days"],
        "study_hours": round(int(month_study_min or 0) / 60.0, 2),
        "target_hours": current_phase["target_hours"] if current_phase else 150.0,
    }

    # Weekly progress
    wk_num = week_number_for_date(mission_date, 2027)
    wk_start, wk_end = week_date_range(wk_num, 2027)
    wk_att = [r for r in all_att if wk_start <= r.record_date <= wk_end]
    wk_metrics = compute_attendance_metrics(wk_att, reference_today=today)
    wk_tasks_total = db.execute(
        select(func.count(DailyTask.id))
        .join(DailyPlan, DailyTask.daily_plan_id == DailyPlan.id)
        .where(DailyPlan.plan_date.between(wk_start, wk_end))
    ).scalar_one()
    wk_tasks_done = db.execute(
        select(func.count(DailyTask.id))
        .join(DailyPlan, DailyTask.daily_plan_id == DailyPlan.id)
        .where(DailyPlan.plan_date.between(wk_start, wk_end), DailyTask.is_completed.is_(True))
    ).scalar_one()
    wk_study_min = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date.between(wk_start, wk_end)
        )
    ).scalar_one()

    weekly_progress = {
        "week_number": wk_num,
        "start_date": wk_start.isoformat(),
        "end_date": wk_end.isoformat(),
        "tasks_completed": int(wk_tasks_done),
        "tasks_total": int(wk_tasks_total),
        "completion_percentage": round((wk_tasks_done / wk_tasks_total) * 100.0, 2) if wk_tasks_total else 0.0,
        "attendance_percentage": wk_metrics["attendance_percentage"],
        "present_days": wk_metrics["present_days"],
        "study_hours": round(int(wk_study_min or 0) / 60.0, 2),
    }

    # Recent activity (completed tasks, study sessions, completed topics)
    recent_activity = []
    recent_tasks = db.execute(
        select(DailyTask, DailyPlan.plan_date)
        .join(DailyPlan, DailyTask.daily_plan_id == DailyPlan.id)
        .where(DailyTask.is_completed.is_(True), DailyTask.completed_at.is_not(None))
        .order_by(DailyTask.completed_at.desc())
        .limit(6)
    ).all()
    for task, pdate in recent_tasks:
        recent_activity.append(
            {
                "type": "task_completed",
                "title": task.title,
                "category": task.category,
                "timestamp": to_ist_iso(task.completed_at),
                "meta": f"Task · {pdate.isoformat()}",
            }
        )

    recent_sessions = db.execute(
        select(StudySession).order_by(StudySession.ended_at.desc()).limit(5)
    ).scalars().all()
    for sess in recent_sessions:
        recent_activity.append(
            {
                "type": "study_session",
                "title": sess.title or f"{sess.category} Study Session",
                "category": sess.category,
                "timestamp": to_ist_iso(sess.ended_at),
                "meta": f"{round(sess.duration_minutes / 60.0, 2)}h · {sess.session_date.isoformat()}",
            }
        )

    recent_topics = db.execute(
        select(RoadmapTopic)
        .where(RoadmapTopic.is_completed.is_(True), RoadmapTopic.completed_at.is_not(None))
        .order_by(RoadmapTopic.completed_at.desc())
        .limit(4)
    ).scalars().all()
    for top in recent_topics:
        recent_activity.append(
            {
                "type": "topic_completed",
                "title": top.title,
                "category": top.category,
                "timestamp": to_ist_iso(top.completed_at),
                "meta": "Milestone completed" if top.is_milestone else "Roadmap topic",
            }
        )

    recent_activity.sort(key=lambda x: x["timestamp"] or "", reverse=True)
    recent_activity = recent_activity[:10]

    # Upcoming milestones
    upcoming_ms = db.execute(
        select(RoadmapTopic, RoadmapPhase.month_number, RoadmapPhase.title)
        .join(RoadmapPhase, RoadmapTopic.phase_id == RoadmapPhase.id)
        .where(RoadmapTopic.is_milestone.is_(True), RoadmapTopic.is_completed.is_(False))
        .order_by(RoadmapPhase.month_number, RoadmapTopic.order_index)
        .limit(6)
    ).all()
    upcoming_milestones = [
        {
            "id": topic.id,
            "title": topic.title,
            "category": topic.category,
            "month_number": m_num,
            "phase_title": p_title,
            "estimated_hours": topic.estimated_hours,
        }
        for topic, m_num, p_title in upcoming_ms
    ]

    # Projects summary
    all_projects = db.execute(select(Project)).scalars().all()
    projects_summary = {
        "total": len(all_projects),
        "planned": sum(1 for p in all_projects if p.status == "Planned"),
        "in_progress": sum(1 for p in all_projects if p.status == "In Progress"),
        "completed": sum(1 for p in all_projects if p.status == "Completed"),
    }

    day_num = day_of_year_2027(mission_date)
    quote = MOTIVATIONAL_QUOTES[(day_num - 1) % len(MOTIVATIONAL_QUOTES)]

    return {
        "owner_name": owner_name,
        "tagline": tagline,
        "current_date": mission_date,
        "current_time_ist": to_ist_iso(now_ist()),
        "day_number": day_num,
        "total_days": 365,
        "days_remaining": days_remaining_in_2027(mission_date),
        "completed_days": att_metrics["present_days"],
        "partial_days": att_metrics["partial_days"],
        "absent_days": att_metrics["absent_days"],
        "attendance_percentage": att_metrics["attendance_percentage"],
        "weighted_attendance_percentage": att_metrics["weighted_attendance_percentage"],
        "current_streak": att_metrics["current_streak"],
        "longest_streak": att_metrics["longest_streak"],
        "total_study_hours": round(int(total_study_min or 0) / 60.0, 2),
        "today_study_hours": round(int(today_study_min or 0) / 60.0, 2),
        "daily_study_target_hours": target_hours,
        "overall_roadmap_percentage": rm_pct,
        "roadmap_completed_topics": rm_done,
        "roadmap_total_topics": rm_total,
        "quote": quote,
        "current_phase": current_phase,
        "today_plan": today_plan_dict,
        "monthly_progress": monthly_progress,
        "weekly_progress": weekly_progress,
        "recent_activity": recent_activity,
        "upcoming_milestones": upcoming_milestones,
        "projects_summary": projects_summary,
    }
