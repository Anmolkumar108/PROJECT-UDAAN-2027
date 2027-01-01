"""Dedicated Attendance Automation Service.

Attendance Rules:
- All required tasks completed (required_total > 0) => PRESENT
- Some required tasks completed (0 < required_completed < required_total) => PARTIAL
- Future date (record_date > today_ist) => UPCOMING
- Today (record_date == today_ist) with 0 required tasks completed => PENDING
  (Not marked ABSENT until the day actually ends.)
- Past date (record_date < today_ist) with 0 required tasks completed
  OR no daily plan / no required tasks after day ends => ABSENT

Historical Preservation:
- Existing task completion timestamps are never silently rewritten.
- first_completed_at / last_completed_at are derived faithfully from completed_at values.
- Attendance percentage is calculated from eligible days (excluding UPCOMING and
  excluding an uncompleted PENDING today).
"""

from datetime import date, timedelta
from typing import Iterable, List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.timezone import now_ist, today_ist
from app.models.attendance import AttendanceRecord
from app.models.daily import DailyPlan, DailyTask
from app.models.study import StudySession


def determine_status(
    record_date: date,
    required_total: int,
    required_completed: int,
    reference_today: Optional[date] = None,
) -> str:
    """Compute attendance status string for a given date and task counts."""
    ref_today = reference_today or today_ist()

    if record_date > ref_today:
        return "UPCOMING"

    if required_total > 0:
        if required_completed >= required_total:
            return "PRESENT"
        if required_completed > 0:
            return "PARTIAL"
        # 0 required completed
        return "PENDING" if record_date == ref_today else "ABSENT"

    # No required tasks (or no plan)
    if record_date == ref_today:
        return "PENDING"
    return "ABSENT"


def recalculate_attendance_for_date(
    db: Session,
    target_date: date,
    reference_today: Optional[date] = None,
    commit: bool = True,
) -> AttendanceRecord:
    """Recalculate and persist AttendanceRecord for a single date."""
    plan = db.execute(
        select(DailyPlan)
        .options(selectinload(DailyPlan.tasks))
        .where(DailyPlan.plan_date == target_date)
    ).scalar_one_or_none()

    study_minutes = db.execute(
        select(func.coalesce(func.sum(StudySession.duration_minutes), 0)).where(
            StudySession.session_date == target_date
        )
    ).scalar_one()

    tasks: List[DailyTask] = list(plan.tasks) if plan else []
    required_tasks = [t for t in tasks if t.is_required]
    optional_tasks = [t for t in tasks if not t.is_required]

    required_total = len(required_tasks)
    required_completed = sum(1 for t in required_tasks if t.is_completed)
    optional_total = len(optional_tasks)
    optional_completed = sum(1 for t in optional_tasks if t.is_completed)

    if required_total > 0:
        completion_pct = round((required_completed / required_total) * 100.0, 2)
    elif len(tasks) > 0:
        done_all = sum(1 for t in tasks if t.is_completed)
        completion_pct = round((done_all / len(tasks)) * 100.0, 2)
    else:
        completion_pct = 0.0

    status = determine_status(
        record_date=target_date,
        required_total=required_total,
        required_completed=required_completed,
        reference_today=reference_today,
    )

    completed_timestamps = [t.completed_at for t in tasks if t.is_completed and t.completed_at]
    first_completed = min(completed_timestamps) if completed_timestamps else None
    last_completed = max(completed_timestamps) if completed_timestamps else None

    record = db.execute(
        select(AttendanceRecord).where(AttendanceRecord.record_date == target_date)
    ).scalar_one_or_none()

    now = now_ist()
    if record is None:
        record = AttendanceRecord(
            record_date=target_date,
            daily_plan_id=plan.id if plan else None,
            status=status,
            required_total=required_total,
            required_completed=required_completed,
            optional_total=optional_total,
            optional_completed=optional_completed,
            completion_percentage=completion_pct,
            study_minutes=int(study_minutes or 0),
            first_completed_at=first_completed,
            last_completed_at=last_completed,
            last_calculated_at=now,
        )
        db.add(record)
    else:
        record.daily_plan_id = plan.id if plan else None
        record.status = status
        record.required_total = required_total
        record.required_completed = required_completed
        record.optional_total = optional_total
        record.optional_completed = optional_completed
        record.completion_percentage = completion_pct
        record.study_minutes = int(study_minutes or 0)
        # Preserve earliest historical completion timestamp if present
        if first_completed is not None:
            if record.first_completed_at is None or first_completed < record.first_completed_at:
                record.first_completed_at = first_completed
        record.last_completed_at = last_completed
        record.last_calculated_at = now

    if commit:
        db.commit()
        db.refresh(record)
    else:
        db.flush()

    return record


def sync_attendance_for_year(
    db: Session,
    year: int = 2027,
    reference_today: Optional[date] = None,
) -> None:
    """Ensure every date in the year has an up-to-date attendance record.

    Uses bulk loading so syncing 365 days runs in a few milliseconds.
    """
    ref_today = reference_today or today_ist()
    year_start = date(year, 1, 1)
    year_end = date(year, 12, 31)

    plans = db.execute(
        select(DailyPlan)
        .options(selectinload(DailyPlan.tasks))
        .where(DailyPlan.plan_date.between(year_start, year_end))
    ).scalars().all()
    plan_by_date = {p.plan_date: p for p in plans}

    study_rows = db.execute(
        select(
            StudySession.session_date,
            func.coalesce(func.sum(StudySession.duration_minutes), 0),
        )
        .where(StudySession.session_date.between(year_start, year_end))
        .group_by(StudySession.session_date)
    ).all()
    study_by_date = {row[0]: int(row[1]) for row in study_rows}

    existing_records = db.execute(
        select(AttendanceRecord).where(
            AttendanceRecord.record_date.between(year_start, year_end)
        )
    ).scalars().all()
    record_by_date = {r.record_date: r for r in existing_records}

    now = now_ist()
    current = year_start
    changed = False
    while current <= year_end:
        plan = plan_by_date.get(current)
        tasks = list(plan.tasks) if plan else []
        req_tasks = [t for t in tasks if t.is_required]
        opt_tasks = [t for t in tasks if not t.is_required]
        req_total = len(req_tasks)
        req_done = sum(1 for t in req_tasks if t.is_completed)
        opt_total = len(opt_tasks)
        opt_done = sum(1 for t in opt_tasks if t.is_completed)
        study_min = study_by_date.get(current, 0)

        if req_total > 0:
            pct = round((req_done / req_total) * 100.0, 2)
        elif len(tasks) > 0:
            pct = round((sum(1 for t in tasks if t.is_completed) / len(tasks)) * 100.0, 2)
        else:
            pct = 0.0

        status = determine_status(current, req_total, req_done, ref_today)
        completed_ts = [t.completed_at for t in tasks if t.is_completed and t.completed_at]
        first_ts = min(completed_ts) if completed_ts else None
        last_ts = max(completed_ts) if completed_ts else None

        rec = record_by_date.get(current)
        if rec is None:
            db.add(
                AttendanceRecord(
                    record_date=current,
                    daily_plan_id=plan.id if plan else None,
                    status=status,
                    required_total=req_total,
                    required_completed=req_done,
                    optional_total=opt_total,
                    optional_completed=opt_done,
                    completion_percentage=pct,
                    study_minutes=study_min,
                    first_completed_at=first_ts,
                    last_completed_at=last_ts,
                    last_calculated_at=now,
                )
            )
            changed = True
        else:
            needs_update = (
                rec.daily_plan_id != (plan.id if plan else None)
                or rec.status != status
                or rec.required_total != req_total
                or rec.required_completed != req_done
                or rec.optional_total != opt_total
                or rec.optional_completed != opt_done
                or rec.completion_percentage != pct
                or rec.study_minutes != study_min
                or rec.last_completed_at != last_ts
            )
            if needs_update:
                rec.daily_plan_id = plan.id if plan else None
                rec.status = status
                rec.required_total = req_total
                rec.required_completed = req_done
                rec.optional_total = opt_total
                rec.optional_completed = opt_done
                rec.completion_percentage = pct
                rec.study_minutes = study_min
                if first_ts is not None and (
                    rec.first_completed_at is None or first_ts < rec.first_completed_at
                ):
                    rec.first_completed_at = first_ts
                rec.last_completed_at = last_ts
                rec.last_calculated_at = now
                changed = True

        current += timedelta(days=1)

    if changed:
        db.commit()


def calculate_streaks(
    records: Iterable[AttendanceRecord],
    reference_today: Optional[date] = None,
) -> tuple[int, int]:
    """Return (current_streak, longest_streak) based on PRESENT days."""
    ref_today = reference_today or today_ist()
    sorted_recs = sorted(records, key=lambda r: r.record_date)

    # Longest streak across all dates
    longest = 0
    running = 0
    prev_date: Optional[date] = None
    for rec in sorted_recs:
        if rec.status == "PRESENT":
            if prev_date is not None and rec.record_date == prev_date + timedelta(days=1):
                running += 1
            else:
                running = 1
            prev_date = rec.record_date
            if running > longest:
                longest = running
        else:
            running = 0
            prev_date = None

    # Current streak ending today (or yesterday if today is still PENDING/PARTIAL)
    by_date = {r.record_date: r.status for r in sorted_recs}
    cursor = ref_today
    if by_date.get(cursor) != "PRESENT":
        # Allow active streak carried from yesterday while today is still open
        if by_date.get(cursor) in ("PENDING", "PARTIAL", "UPCOMING", None):
            cursor = cursor - timedelta(days=1)

    current = 0
    while by_date.get(cursor) == "PRESENT":
        current += 1
        cursor -= timedelta(days=1)

    return current, longest


def compute_attendance_metrics(
    records: List[AttendanceRecord],
    reference_today: Optional[date] = None,
) -> dict:
    """Compute counts, strict & weighted attendance percentages, and streaks."""
    ref_today = reference_today or today_ist()

    present = sum(1 for r in records if r.status == "PRESENT")
    partial = sum(1 for r in records if r.status == "PARTIAL")
    absent = sum(1 for r in records if r.status == "ABSENT")
    pending = sum(1 for r in records if r.status == "PENDING")
    upcoming = sum(1 for r in records if r.status == "UPCOMING")

    # Eligible days = past days + today if today already has PRESENT/PARTIAL status
    eligible = present + partial + absent
    if eligible > 0:
        attendance_pct = round((present / eligible) * 100.0, 2)
        weighted_pct = round(((present + 0.5 * partial) / eligible) * 100.0, 2)
    else:
        attendance_pct = 0.0
        weighted_pct = 0.0

    current_streak, longest_streak = calculate_streaks(records, ref_today)

    return {
        "eligible_days": eligible,
        "present_days": present,
        "partial_days": partial,
        "absent_days": absent,
        "pending_days": pending,
        "upcoming_days": upcoming,
        "attendance_percentage": attendance_pct,
        "weighted_attendance_percentage": weighted_pct,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
    }


def get_yearly_attendance_summary(
    db: Session,
    year: int = 2027,
    month: Optional[int] = None,
    status_filter: Optional[str] = None,
) -> dict:
    """Return full attendance summary and filtered records for calendar/list views."""
    sync_attendance_for_year(db, year=year)

    all_records = db.execute(
        select(AttendanceRecord)
        .where(AttendanceRecord.record_date.between(date(year, 1, 1), date(year, 12, 31)))
        .order_by(AttendanceRecord.record_date)
    ).scalars().all()

    filtered = all_records
    if month is not None:
        filtered = [r for r in filtered if r.record_date.month == month]
    if status_filter:
        filtered = [r for r in filtered if r.status == status_filter.upper()]

    metrics = compute_attendance_metrics(all_records if month is None else filtered)
    return {
        "year": year,
        "total_days_in_year": len(all_records),
        **metrics,
        "records": filtered,
    }
