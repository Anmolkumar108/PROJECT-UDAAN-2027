from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel

from app.schemas.common import ORMBase


class AttendanceRecordOut(ORMBase):
    id: int
    record_date: date
    daily_plan_id: Optional[int] = None
    status: str
    required_total: int
    required_completed: int
    optional_total: int
    optional_completed: int
    completion_percentage: float
    study_minutes: int
    first_completed_at: Optional[datetime] = None
    last_completed_at: Optional[datetime] = None
    last_calculated_at: datetime
    is_locked: bool
    notes: Optional[str] = None


class AttendanceSummaryOut(BaseModel):
    year: int
    total_days_in_year: int
    eligible_days: int
    present_days: int
    partial_days: int
    absent_days: int
    pending_days: int
    upcoming_days: int
    attendance_percentage: float
    weighted_attendance_percentage: float
    current_streak: int
    longest_streak: int
    records: List[AttendanceRecordOut] = []
