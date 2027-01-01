from datetime import date
from typing import List, Optional

from pydantic import BaseModel

from app.schemas.daily import DailyPlanOut


class DashboardOut(BaseModel):
    owner_name: str
    tagline: str
    current_date: date
    current_time_ist: str
    day_number: int
    total_days: int
    days_remaining: int
    completed_days: int
    partial_days: int
    absent_days: int
    attendance_percentage: float
    weighted_attendance_percentage: float
    current_streak: int
    longest_streak: int
    total_study_hours: float
    today_study_hours: float
    daily_study_target_hours: float
    overall_roadmap_percentage: float
    roadmap_completed_topics: int
    roadmap_total_topics: int
    quote: dict
    current_phase: Optional[dict] = None
    today_plan: DailyPlanOut
    monthly_progress: dict
    weekly_progress: dict
    recent_activity: List[dict]
    upcoming_milestones: List[dict]
    projects_summary: dict
