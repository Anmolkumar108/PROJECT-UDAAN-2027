from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field


class WeeklyTargetItem(BaseModel):
    title: str
    completed: bool = False


class WeeklyReviewUpdate(BaseModel):
    main_objective: Optional[str] = Field(default=None, max_length=255)
    targets: Optional[List[WeeklyTargetItem]] = None
    wins: Optional[str] = None
    challenges: Optional[str] = None
    reflection: Optional[str] = None
    rating: Optional[int] = Field(default=None, ge=1, le=5)


class WeeklyDaySummary(BaseModel):
    plan_date: date
    day_name: str
    day_number: int
    main_objective: str
    attendance_status: str
    total_tasks: int
    completed_tasks: int
    required_total: int
    required_completed: int
    completion_percentage: float
    study_hours: float


class WeeklyReportOut(BaseModel):
    year: int
    week_number: int
    phase_id: Optional[int] = None
    phase_title: Optional[str] = None
    start_date: date
    end_date: date
    week_title: str
    main_objective: str
    targets: List[WeeklyTargetItem]
    wins: Optional[str] = None
    challenges: Optional[str] = None
    reflection: Optional[str] = None
    rating: Optional[int] = None
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    required_total: int
    required_completed: int
    completion_percentage: float
    study_hours: float
    attendance_percentage: float
    present_days: int
    partial_days: int
    absent_days: int
    days: List[WeeklyDaySummary]


class MonthlyReviewUpdate(BaseModel):
    main_objectives: Optional[str] = None
    wins: Optional[str] = None
    challenges: Optional[str] = None
    reflection: Optional[str] = None
    rating: Optional[int] = Field(default=None, ge=1, le=5)


class MonthlyReportOut(BaseModel):
    year: int
    month_number: int
    month_name: str
    phase_id: int
    title: str
    subtitle: Optional[str] = None
    description: Optional[str] = None
    status: str
    target_hours: float
    accent_color: str
    main_objectives: Optional[str] = None
    wins: Optional[str] = None
    challenges: Optional[str] = None
    reflection: Optional[str] = None
    rating: Optional[int] = None
    total_topics: int
    completed_topics: int
    topic_completion_percentage: float
    milestones: List[dict]
    topics: List[dict]
    study_hours: float
    attendance_percentage: float
    present_days: int
    partial_days: int
    absent_days: int
    eligible_days: int
    tasks_completed: int
    tasks_total: int
