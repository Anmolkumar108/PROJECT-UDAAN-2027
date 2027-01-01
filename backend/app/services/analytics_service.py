"""Analytics aggregation and CSV export service."""

import calendar
import csv
import io
from collections import defaultdict
from datetime import date, timedelta
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.timezone import today_ist, week_number_for_date
from app.models.attendance import AttendanceRecord
from app.models.daily import DailyPlan, DailyTask
from app.models.roadmap import RoadmapPhase
from app.models.study import StudySession
from app.services.attendance_service import compute_attendance_metrics, sync_attendance_for_year


def get_analytics_data(
    db: Session,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    year: int = 2027,
) -> dict:
    """Compute analytics charts and comparisons for a given date range."""
    sync_attendance_for_year(db, year=year)

    start = date_from or date(year, 1, 1)
    end = date_to or date(year, 12, 31)
    if start > end:
        start, end = end, start

    att_records = db.execute(
        select(AttendanceRecord)
        .where(AttendanceRecord.record_date.between(start, end))
        .order_by(AttendanceRecord.record_date)
    ).scalars().all()
    att_metrics = compute_attendance_metrics(att_records)

    all_year_att = db.execute(
        select(AttendanceRecord)
        .where(AttendanceRecord.record_date.between(date(year, 1, 1), date(year, 12, 31)))
        .order_by(AttendanceRecord.record_date)
    ).scalars().all()

    plans = db.execute(
        select(DailyPlan)
        .options(selectinload(DailyPlan.tasks))
        .where(DailyPlan.plan_date.between(start, end))
        .order_by(DailyPlan.plan_date)
    ).scalars().all()

    sessions = db.execute(
        select(StudySession)
        .where(StudySession.session_date.between(start, end))
        .order_by(StudySession.session_date)
    ).scalars().all()

    # Category-wise task completion & study hours
    cat_tasks_total = defaultdict(int)
    cat_tasks_done = defaultdict(int)
    cat_study_min = defaultdict(int)

    for plan in plans:
        for t in plan.tasks:
            cat_tasks_total[t.category] += 1
            if t.is_completed:
                cat_tasks_done[t.category] += 1

    total_study_min = 0
    study_days_set = set()
    study_by_week = defaultdict(int)
    study_by_month = defaultdict(int)
    study_by_date = defaultdict(int)

    for sess in sessions:
        dur = int(sess.duration_minutes or 0)
        cat_study_min[sess.category] += dur
        total_study_min += dur
        if dur > 0:
            study_days_set.add(sess.session_date)
        wk = week_number_for_date(sess.session_date, year)
        study_by_week[wk] += dur
        study_by_month[sess.session_date.month] += dur
        study_by_date[sess.session_date] += dur

    all_categories = sorted(set(cat_tasks_total.keys()) | set(cat_study_min.keys()))
    category_progress = [
        {
            "category": cat,
            "tasks_total": cat_tasks_total[cat],
            "tasks_completed": cat_tasks_done[cat],
            "completion_percentage": round(
                (cat_tasks_done[cat] / cat_tasks_total[cat]) * 100.0, 2
            ) if cat_tasks_total[cat] else 0.0,
            "study_hours": round(cat_study_min[cat] / 60.0, 2),
        }
        for cat in all_categories
    ]
    category_progress.sort(key=lambda x: (-x["study_hours"], -x["tasks_completed"], x["category"]))

    # Monthly attendance & comparison
    monthly_attendance = []
    monthly_comparison = []
    plans_by_month = defaultdict(list)
    for p in plans:
        plans_by_month[p.plan_date.month].append(p)

    for m in range(1, 13):
        m_recs = [r for r in all_year_att if r.record_date.month == m]
        mm = compute_attendance_metrics(m_recs)
        m_plans = plans_by_month.get(m, [])
        m_tasks_total = sum(len(p.tasks) for p in m_plans)
        m_tasks_done = sum(sum(1 for t in p.tasks if t.is_completed) for p in m_plans)
        m_hours = round(study_by_month.get(m, 0) / 60.0, 2)
        m_label = calendar.month_abbr[m]

        monthly_attendance.append(
            {
                "month_number": m,
                "month": m_label,
                "present": mm["present_days"],
                "partial": mm["partial_days"],
                "absent": mm["absent_days"],
                "upcoming": mm["upcoming_days"],
                "attendance_percentage": mm["attendance_percentage"],
            }
        )
        monthly_comparison.append(
            {
                "month_number": m,
                "month": m_label,
                "study_hours": m_hours,
                "tasks_completed": m_tasks_done,
                "tasks_total": m_tasks_total,
                "task_completion_percentage": round(
                    (m_tasks_done / m_tasks_total) * 100.0, 2
                ) if m_tasks_total else 0.0,
                "attendance_percentage": mm["attendance_percentage"],
            }
        )

    # Weekly learning hours (12 recent or active weeks in range)
    start_wk = week_number_for_date(start, year)
    end_wk = week_number_for_date(end, year)
    weekly_study_hours = []
    for wk in range(start_wk, min(end_wk + 1, start_wk + 16)):
        weekly_study_hours.append(
            {
                "week_number": wk,
                "label": f"W{wk}",
                "hours": round(study_by_week.get(wk, 0) / 60.0, 2),
            }
        )

    # Daily task completion series (up to 31 days ending at min(end, today) or start+30)
    today = today_ist()
    focus_end = min(end, max(today, start + timedelta(days=13)))
    focus_start = max(start, focus_end - timedelta(days=29))
    plan_by_date = {p.plan_date: p for p in plans}
    daily_task_completion = []
    study_consistency = []
    cursor = focus_start
    while cursor <= focus_end:
        p = plan_by_date.get(cursor)
        total = len(p.tasks) if p else 0
        done = sum(1 for t in p.tasks if t.is_completed) if p else 0
        pct = round((done / total) * 100.0, 2) if total else 0.0
        hrs = round(study_by_date.get(cursor, 0) / 60.0, 2)
        daily_task_completion.append(
            {
                "date": cursor.isoformat(),
                "label": cursor.strftime("%d %b"),
                "completed": done,
                "total": total,
                "completion_percentage": pct,
            }
        )
        study_consistency.append(
            {
                "date": cursor.isoformat(),
                "label": cursor.strftime("%d %b"),
                "hours": hrs,
                "hit_target": hrs >= 6.0,
            }
        )
        cursor += timedelta(days=1)

    # Roadmap phase completion
    phases = db.execute(
        select(RoadmapPhase)
        .options(selectinload(RoadmapPhase.topics))
        .where(RoadmapPhase.year == year)
        .order_by(RoadmapPhase.month_number)
    ).scalars().all()
    roadmap_phase_completion = []
    rm_total = 0
    rm_done = 0
    for ph in phases:
        t_tot = len(ph.topics)
        t_dn = sum(1 for t in ph.topics if t.is_completed)
        rm_total += t_tot
        rm_done += t_dn
        roadmap_phase_completion.append(
            {
                "month_number": ph.month_number,
                "month": calendar.month_abbr[ph.month_number],
                "title": ph.title,
                "completed": t_dn,
                "total": t_tot,
                "percentage": round((t_dn / t_tot) * 100.0, 2) if t_tot else 0.0,
            }
        )

    total_tasks_in_range = sum(len(p.tasks) for p in plans)
    done_tasks_in_range = sum(sum(1 for t in p.tasks if t.is_completed) for p in plans)

    return {
        "date_from": start,
        "date_to": end,
        "summary": {
            "attendance_percentage": att_metrics["attendance_percentage"],
            "weighted_attendance_percentage": att_metrics["weighted_attendance_percentage"],
            "present_days": att_metrics["present_days"],
            "partial_days": att_metrics["partial_days"],
            "absent_days": att_metrics["absent_days"],
            "eligible_days": att_metrics["eligible_days"],
            "current_streak": att_metrics["current_streak"],
            "longest_streak": att_metrics["longest_streak"],
            "total_study_hours": round(total_study_min / 60.0, 2),
            "study_days": len(study_days_set),
            "avg_study_hours_per_active_day": round((total_study_min / 60.0) / len(study_days_set), 2)
            if study_days_set else 0.0,
            "tasks_completed": done_tasks_in_range,
            "tasks_total": total_tasks_in_range,
            "task_completion_percentage": round(
                (done_tasks_in_range / total_tasks_in_range) * 100.0, 2
            ) if total_tasks_in_range else 0.0,
            "roadmap_completion_percentage": round((rm_done / rm_total) * 100.0, 2) if rm_total else 0.0,
        },
        "yearly_attendance_distribution": {
            "present": att_metrics["present_days"],
            "partial": att_metrics["partial_days"],
            "absent": att_metrics["absent_days"],
            "pending": att_metrics["pending_days"],
            "upcoming": att_metrics["upcoming_days"],
        },
        "monthly_attendance": monthly_attendance,
        "weekly_study_hours": weekly_study_hours,
        "daily_task_completion": daily_task_completion,
        "category_progress": category_progress,
        "roadmap_phase_completion": roadmap_phase_completion,
        "monthly_comparison": monthly_comparison,
        "study_consistency": study_consistency,
    }


def export_attendance_csv(
    db: Session,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> str:
    """Export attendance records as RFC-4180 CSV text."""
    sync_attendance_for_year(db, year=2027)
    start = date_from or date(2027, 1, 1)
    end = date_to or date(2027, 12, 31)

    records = db.execute(
        select(AttendanceRecord)
        .where(AttendanceRecord.record_date.between(start, end))
        .order_by(AttendanceRecord.record_date)
    ).scalars().all()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "date",
            "status",
            "required_completed",
            "required_total",
            "optional_completed",
            "optional_total",
            "completion_percentage",
            "study_minutes",
            "first_completed_at",
            "last_completed_at",
        ]
    )
    for r in records:
        writer.writerow(
            [
                r.record_date.isoformat(),
                r.status,
                r.required_completed,
                r.required_total,
                r.optional_completed,
                r.optional_total,
                r.completion_percentage,
                r.study_minutes,
                r.first_completed_at.isoformat() if r.first_completed_at else "",
                r.last_completed_at.isoformat() if r.last_completed_at else "",
            ]
        )
    return buf.getvalue()


def export_tasks_csv(
    db: Session,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> str:
    """Export daily task records as RFC-4180 CSV text."""
    start = date_from or date(2027, 1, 1)
    end = date_to or date(2027, 12, 31)

    rows = db.execute(
        select(DailyTask, DailyPlan.plan_date, DailyPlan.day_number)
        .join(DailyPlan, DailyTask.daily_plan_id == DailyPlan.id)
        .where(DailyPlan.plan_date.between(start, end))
        .order_by(DailyPlan.plan_date, DailyTask.order_index, DailyTask.id)
    ).all()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "plan_date",
            "day_number",
            "task_id",
            "title",
            "category",
            "priority",
            "is_required",
            "is_completed",
            "completed_at",
            "estimated_minutes",
            "actual_minutes",
            "notes",
        ]
    )
    for task, pdate, dnum in rows:
        writer.writerow(
            [
                pdate.isoformat(),
                dnum,
                task.id,
                task.title,
                task.category,
                task.priority,
                task.is_required,
                task.is_completed,
                task.completed_at.isoformat() if task.completed_at else "",
                task.estimated_minutes,
                task.actual_minutes,
                task.notes or "",
            ]
        )
    return buf.getvalue()
