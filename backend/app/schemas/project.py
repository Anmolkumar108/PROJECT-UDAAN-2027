from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.core.constants import PROJECT_STATUSES
from app.schemas.common import ORMBase


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=180)
    description: Optional[str] = None
    tech_stack: str = Field(default="", max_length=300)
    start_date: Optional[date] = None
    target_date: Optional[date] = None
    completed_date: Optional[date] = None
    status: str = Field(default="Planned")
    github_url: Optional[str] = Field(default=None, max_length=500)
    live_url: Optional[str] = Field(default=None, max_length=500)
    notes: Optional[str] = None
    is_featured: bool = False

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in PROJECT_STATUSES:
            raise ValueError(f"status must be one of {PROJECT_STATUSES}")
        return v


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=180)
    description: Optional[str] = None
    tech_stack: Optional[str] = Field(default=None, max_length=300)
    start_date: Optional[date] = None
    target_date: Optional[date] = None
    completed_date: Optional[date] = None
    status: Optional[str] = None
    github_url: Optional[str] = Field(default=None, max_length=500)
    live_url: Optional[str] = Field(default=None, max_length=500)
    notes: Optional[str] = None
    is_featured: Optional[bool] = None

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in PROJECT_STATUSES:
            raise ValueError(f"status must be one of {PROJECT_STATUSES}")
        return v


class ProjectOut(ORMBase):
    id: int
    name: str
    description: Optional[str] = None
    tech_stack: str
    start_date: Optional[date] = None
    target_date: Optional[date] = None
    completed_date: Optional[date] = None
    status: str
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    notes: Optional[str] = None
    is_featured: bool
    created_at: datetime
    updated_at: datetime
