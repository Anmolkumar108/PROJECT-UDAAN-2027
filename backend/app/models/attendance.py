from datetime import date, datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.timezone import now_ist
from app.database.base import Base, TimestampMixin


class AttendanceRecord(Base, TimestampMixin):
    """Stores calculated daily attendance state while preserving historical timestamps."""

    __tablename__ = "attendance_records"
    __table_args__ = (
        UniqueConstraint("record_date", name="uq_attendance_records_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    record_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    daily_plan_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("daily_plans.id", ondelete="SET NULL"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(20), default="UPCOMING", nullable=False, index=True)
    required_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    required_completed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    optional_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    optional_completed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completion_percentage: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    study_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    first_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    last_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    last_calculated_at: Mapped[datetime] = mapped_column(DateTime, default=now_ist, nullable=False)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    daily_plan: Mapped[Optional["DailyPlan"]] = relationship(
        "DailyPlan", back_populates="attendance_record"
    )
