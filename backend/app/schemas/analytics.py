from datetime import date
from typing import List, Optional

from pydantic import BaseModel


class AnalyticsOut(BaseModel):
    date_from: date
    date_to: date
    summary: dict
    yearly_attendance_distribution: dict
    monthly_attendance: List[dict]
    weekly_study_hours: List[dict]
    daily_task_completion: List[dict]
    category_progress: List[dict]
    roadmap_phase_completion: List[dict]
    monthly_comparison: List[dict]
    study_consistency: List[dict]
