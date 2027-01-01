from datetime import datetime

from sqlalchemy import DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.core.timezone import now_ist


class Base(DeclarativeBase):
    """Base declarative class for all UDAAN 2027 SQLAlchemy 2.x models."""


class TimestampMixin:
    """Adds created_at and updated_at timestamps in Asia/Kolkata local time."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=now_ist, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=now_ist, onupdate=now_ist, nullable=False
    )
