from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import ORMBase


class DailyTaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=220)
    description: Optional[str] = None
    category: str = Field(default="Python", max_length=50)
    priority: str = Field(default="Medium", max_length=20)
    is_required: bool = True
    estimated_minutes: int = Field(default=60, ge=0, le=1440)
    actual_minutes: int = Field(default=0, ge=0, le=1440)
    notes: Optional[str] = None
    order_index: int = 0


class DailyTaskCreate(DailyTaskBase):
    plan_date: Optional[date] = None
    daily_plan_id: Optional[int] = None


class DailyTaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=220)
    description: Optional[str] = None
    category: Optional[str] = Field(default=None, max_length=50)
    priority: Optional[str] = Field(default=None, max_length=20)
    is_required: Optional[bool] = None
    is_completed: Optional[bool] = None
    estimated_minutes: Optional[int] = Field(default=None, ge=0, le=1440)
    actual_minutes: Optional[int] = Field(default=None, ge=0, le=1440)
    notes: Optional[str] = None
    order_index: Optional[int] = None


class DailyTaskOut(ORMBase):
    id: int
    daily_plan_id: int
    title: str
    description: Optional[str] = None
    category: str
    priority: str
    is_required: bool
    is_completed: bool
    completed_at: Optional[datetime] = None
    estimated_minutes: int
    actual_minutes: int
    notes: Optional[str] = None
    order_index: int
    plan_date: Optional[date] = None


class DailyPlanUpdate(BaseModel):
    main_objective: Optional[str] = Field(default=None, max_length=255)
    notes: Optional[str] = None
    reflection: Optional[str] = None
    mood: Optional[str] = Field(default=None, max_length=40)
    target_hours: Optional[float] = Field(default=None, ge=0.5, le=16.0)


class AttendanceSummaryInline(BaseModel):
    status: str
    required_total: int
    required_completed: int
    optional_total: int
    optional_completed: int
    completion_percentage: float
    study_minutes: int
    first_completed_at: Optional[datetime] = None
    last_completed_at: Optional[datetime] = None
    last_calculated_at: Optional[datetime] = None


class DailyPlanOut(ORMBase):
    id: int
    plan_date: date
    day_number: int
    phase_id: Optional[int] = None
    phase_title: Optional[str] = None
    week_id: Optional[int] = None
    week_number: Optional[int] = None
    week_title: Optional[str] = None
    main_objective: str
    notes: Optional[str] = None
    reflection: Optional[str] = None
    mood: Optional[str] = None
    target_hours: float
    tasks: List[DailyTaskOut] = []
    completed_tasks_count: int = 0
    total_tasks_count: int = 0
    required_completed_count: int = 0
    required_total_count: int = 0
    progress_percentage: float = 0.0
    study_hours_logged: float = 0.0
    attendance: Optional[AttendanceSummaryInline] = None
