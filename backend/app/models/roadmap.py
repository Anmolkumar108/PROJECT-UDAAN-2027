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


class RoadmapPhase(Base, TimestampMixin):
    """Represents one of the 12 monthly learning phases in 2027."""

    __tablename__ = "roadmap_phases"
    __table_args__ = (
        UniqueConstraint("year", "month_number", name="uq_roadmap_phase_year_month"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    year: Mapped[int] = mapped_column(Integer, default=2027, nullable=False)
    month_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    subtitle: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="Not Started", nullable=False)
    target_hours: Mapped[float] = mapped_column(Float, default=150.0, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    accent_color: Mapped[str] = mapped_column(String(20), default="#10b981", nullable=False)

    weeks: Mapped[List["RoadmapWeek"]] = relationship(
        "RoadmapWeek",
        back_populates="phase",
        cascade="all, delete-orphan",
        order_by="RoadmapWeek.week_number",
    )
    topics: Mapped[List["RoadmapTopic"]] = relationship(
        "RoadmapTopic",
        back_populates="phase",
        cascade="all, delete-orphan",
        order_by="RoadmapTopic.order_index",
    )
    daily_plans: Mapped[List["DailyPlan"]] = relationship(
        "DailyPlan", back_populates="phase"
    )
    monthly_review: Mapped[Optional["MonthlyReview"]] = relationship(
        "MonthlyReview", back_populates="phase", uselist=False
    )


class RoadmapWeek(Base, TimestampMixin):
    """Represents a weekly milestone inside a monthly phase."""

    __tablename__ = "roadmap_weeks"
    __table_args__ = (
        UniqueConstraint("year", "week_number", name="uq_roadmap_week_year_num"),
        Index("ix_roadmap_weeks_dates", "start_date", "end_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    phase_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("roadmap_phases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    year: Mapped[int] = mapped_column(Integer, default=2027, nullable=False)
    week_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    objective: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="Not Started", nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    phase: Mapped["RoadmapPhase"] = relationship("RoadmapPhase", back_populates="weeks")
    topics: Mapped[List["RoadmapTopic"]] = relationship(
        "RoadmapTopic", back_populates="week", order_by="RoadmapTopic.order_index"
    )
    daily_plans: Mapped[List["DailyPlan"]] = relationship(
        "DailyPlan", back_populates="week"
    )
    weekly_review: Mapped[Optional["WeeklyReview"]] = relationship(
        "WeeklyReview", back_populates="week", uselist=False
    )


class RoadmapTopic(Base, TimestampMixin):
    """Individual learning topic or milestone inside a phase/week."""

    __tablename__ = "roadmap_topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    phase_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("roadmap_phases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    week_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("roadmap_weeks.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(50), default="Python", nullable=False, index=True)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_milestone: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    estimated_hours: Mapped[float] = mapped_column(Float, default=2.0, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    phase: Mapped["RoadmapPhase"] = relationship("RoadmapPhase", back_populates="topics")
    week: Mapped[Optional["RoadmapWeek"]] = relationship("RoadmapWeek", back_populates="topics")
