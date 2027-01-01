from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, model_validator

from app.schemas.common import ORMBase


class StudySessionCreate(BaseModel):
    session_date: date
    category: str = Field(..., min_length=1, max_length=50)
    title: Optional[str] = Field(default=None, max_length=200)
    started_at: datetime
    ended_at: datetime
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_times(self):
        if self.ended_at <= self.started_at:
            raise ValueError("ended_at must be after started_at")
        return self


class StudySessionUpdate(BaseModel):
    session_date: Optional[date] = None
    category: Optional[str] = Field(default=None, min_length=1, max_length=50)
    title: Optional[str] = Field(default=None, max_length=200)
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    notes: Optional[str] = None


class StudySessionOut(ORMBase):
    id: int
    session_date: date
    daily_plan_id: Optional[int] = None
    category: str
    title: Optional[str] = None
    started_at: datetime
    ended_at: datetime
    duration_minutes: int
    notes: Optional[str] = None


class StudyHoursSummaryOut(BaseModel):
    daily_target_hours: float
    today_hours: float
    today_minutes: int
    today_target_progress_pct: float
    week_hours: float
    month_hours: float
    year_hours: float
    total_sessions: int
    category_breakdown: list[dict]
    recent_daily_totals: list[dict]
