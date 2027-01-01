from datetime import date
from typing import Optional

from sqlalchemy import Date, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class WeeklyReview(Base, TimestampMixin):
    """Weekly objective, targets, and reflection report."""

    __tablename__ = "weekly_reviews"
    __table_args__ = (
        UniqueConstraint("year", "week_number", name="uq_weekly_review_year_week"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    year: Mapped[int] = mapped_column(Integer, default=2027, nullable=False)
    week_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    week_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("roadmap_weeks.id", ondelete="SET NULL"), nullable=True, index=True
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    main_objective: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    targets_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    wins: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    challenges: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reflection: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    week: Mapped[Optional["RoadmapWeek"]] = relationship(
        "RoadmapWeek", back_populates="weekly_review"
    )


class MonthlyReview(Base, TimestampMixin):
    """Monthly objective summary and reflection report."""

    __tablename__ = "monthly_reviews"
    __table_args__ = (
        UniqueConstraint("year", "month_number", name="uq_monthly_review_year_month"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    year: Mapped[int] = mapped_column(Integer, default=2027, nullable=False)
    month_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    phase_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("roadmap_phases.id", ondelete="SET NULL"), nullable=True, index=True
    )
    main_objectives: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    wins: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    challenges: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reflection: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    phase: Mapped[Optional["RoadmapPhase"]] = relationship(
        "RoadmapPhase", back_populates="monthly_review"
    )
