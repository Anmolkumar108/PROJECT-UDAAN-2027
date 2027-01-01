from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import ORMBase


class RoadmapTopicBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category: str = Field(default="Python", max_length=50)
    is_milestone: bool = False
    estimated_hours: float = Field(default=2.0, ge=0.0, le=200.0)
    order_index: int = 0
    week_id: Optional[int] = None


class RoadmapTopicCreate(RoadmapTopicBase):
    phase_id: int


class RoadmapTopicUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = Field(default=None, max_length=50)
    is_completed: Optional[bool] = None
    is_milestone: Optional[bool] = None
    estimated_hours: Optional[float] = Field(default=None, ge=0.0, le=200.0)
    order_index: Optional[int] = None
    phase_id: Optional[int] = None
    week_id: Optional[int] = None


class RoadmapTopicBulkCreate(BaseModel):
    lines: List[str] = Field(..., min_length=1, max_length=100)
    category: str = Field(default="Projects", max_length=50)
    estimated_hours: float = Field(default=3.0, ge=0.0, le=200.0)
    is_milestone: bool = False
    week_id: Optional[int] = None


class RoadmapPhaseSwapRequest(BaseModel):
    month_a: int = Field(..., ge=1, le=12)
    month_b: int = Field(..., ge=1, le=12)
    year: int = 2027


class RoadmapTopicOut(ORMBase):
    id: int
    phase_id: int
    week_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    category: str
    is_completed: bool
    completed_at: Optional[datetime] = None
    is_milestone: bool
    estimated_hours: float
    order_index: int


class RoadmapWeekUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=180)
    objective: Optional[str] = None
    status: Optional[str] = None


class RoadmapWeekOut(ORMBase):
    id: int
    phase_id: int
    year: int
    week_number: int
    start_date: date
    end_date: date
    title: str
    objective: Optional[str] = None
    status: str
    order_index: int
    topics: List[RoadmapTopicOut] = []
    completed_topics: int = 0
    total_topics: int = 0
    progress_percentage: float = 0.0


class RoadmapPhaseUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=150)
    subtitle: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    status: Optional[str] = None
    target_hours: Optional[float] = Field(default=None, ge=1.0, le=500.0)
    accent_color: Optional[str] = Field(default=None, max_length=20)
    sync_review_objective: bool = True


class RoadmapPhaseOut(ORMBase):
    id: int
    year: int
    month_number: int
    title: str
    subtitle: Optional[str] = None
    description: Optional[str] = None
    status: str
    target_hours: float
    order_index: int
    accent_color: str
    total_topics: int = 0
    completed_topics: int = 0
    progress_percentage: float = 0.0
    milestones_total: int = 0
    milestones_completed: int = 0
    study_hours_logged: float = 0.0
    weeks: List[RoadmapWeekOut] = []
    topics: List[RoadmapTopicOut] = []
