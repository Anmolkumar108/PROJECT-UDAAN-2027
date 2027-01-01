"""Export all SQLAlchemy models so metadata and Alembic discover all 11 tables."""

from app.models.attendance import AttendanceRecord
from app.models.daily import DailyPlan, DailyTask
from app.models.project import Project
from app.models.review import MonthlyReview, WeeklyReview
from app.models.roadmap import RoadmapPhase, RoadmapTopic, RoadmapWeek
from app.models.settings import AppSettings
from app.models.study import StudySession

__all__ = [
    "RoadmapPhase",
    "RoadmapWeek",
    "RoadmapTopic",
    "DailyPlan",
    "DailyTask",
    "AttendanceRecord",
    "StudySession",
    "Project",
    "WeeklyReview",
    "MonthlyReview",
    "AppSettings",
]
