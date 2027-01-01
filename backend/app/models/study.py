from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class StudySession(Base, TimestampMixin):
    """Focused study time block recorded by the user."""

    __tablename__ = "study_sessions"
    __table_args__ = (
        Index("ix_study_sessions_date_category", "session_date", "category"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    session_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    daily_plan_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("daily_plans.id", ondelete="SET NULL"), nullable=True, index=True
    )
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    title: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    ended_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    daily_plan: Mapped[Optional["DailyPlan"]] = relationship(
        "DailyPlan", back_populates="study_sessions"
    )
