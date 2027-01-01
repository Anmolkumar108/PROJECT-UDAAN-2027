from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class DailyPlan(Base, TimestampMixin):
    """One unique daily plan per calendar date in 2027."""

    __tablename__ = "daily_plans"
    __table_args__ = (
        UniqueConstraint("plan_date", name="uq_daily_plans_plan_date"),
        Index("ix_daily_plans_day_number", "day_number"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    plan_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    phase_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("roadmap_phases.id", ondelete="SET NULL"), nullable=True, index=True
    )
    week_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("roadmap_weeks.id", ondelete="SET NULL"), nullable=True, index=True
    )
    main_objective: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reflection: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    mood: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    target_hours: Mapped[float] = mapped_column(Float, default=6.0, nullable=False)

    phase: Mapped[Optional["RoadmapPhase"]] = relationship(
        "RoadmapPhase", back_populates="daily_plans"
    )
    week: Mapped[Optional["RoadmapWeek"]] = relationship(
        "RoadmapWeek", back_populates="daily_plans"
    )
    tasks: Mapped[List["DailyTask"]] = relationship(
        "DailyTask",
        back_populates="daily_plan",
        cascade="all, delete-orphan",
        order_by="DailyTask.order_index, DailyTask.id",
    )
    attendance_record: Mapped[Optional["AttendanceRecord"]] = relationship(
        "AttendanceRecord", back_populates="daily_plan", uselist=False
    )
    study_sessions: Mapped[List["StudySession"]] = relationship(
        "StudySession", back_populates="daily_plan"
    )


class DailyTask(Base, TimestampMixin):
    """Actionable task belonging to a DailyPlan."""

    __tablename__ = "daily_tasks"
    __table_args__ = (
        Index("ix_daily_tasks_plan_required", "daily_plan_id", "is_required"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    daily_plan_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("daily_plans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(50), default="Python", nullable=False, index=True)
    priority: Mapped[str] = mapped_column(String(20), default="Medium", nullable=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    actual_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    daily_plan: Mapped["DailyPlan"] = relationship("DailyPlan", back_populates="tasks")
