import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.timezone import week_date_range
from app.database.session import get_db
from app.models.review import WeeklyReview
from app.models.roadmap import RoadmapWeek
from app.schemas.review import WeeklyReportOut, WeeklyReviewUpdate
from app.services.review_service import get_weekly_report

router = APIRouter(prefix="/api/weekly", tags=["Weekly Planner"])


@router.get("")
def list_weeks_overview(year: int = 2027, db: Session = Depends(get_db)):
    weeks = db.execute(
        select(RoadmapWeek)
        .where(RoadmapWeek.year == year)
        .order_by(RoadmapWeek.week_number)
    ).scalars().all()
    return [
        {
            "week_number": w.week_number,
            "title": w.title,
            "objective": w.objective,
            "start_date": w.start_date,
            "end_date": w.end_date,
            "status": w.status,
            "phase_id": w.phase_id,
        }
        for w in weeks
    ]


@router.get("/{week_number}", response_model=WeeklyReportOut)
def read_week_report(week_number: int, year: int = 2027, db: Session = Depends(get_db)):
    if not 1 <= week_number <= 52:
        raise HTTPException(status_code=422, detail="week_number must be between 1 and 52")
    return get_weekly_report(db, week_number=week_number, year=year)


@router.put("/{week_number}", response_model=WeeklyReportOut)
@router.patch("/{week_number}", response_model=WeeklyReportOut)
def update_week_review(
    week_number: int,
    payload: WeeklyReviewUpdate,
    year: int = 2027,
    db: Session = Depends(get_db),
):
    if not 1 <= week_number <= 52:
        raise HTTPException(status_code=422, detail="week_number must be between 1 and 52")

    review = db.execute(
        select(WeeklyReview).where(
            WeeklyReview.year == year, WeeklyReview.week_number == week_number
        )
    ).scalar_one_or_none()
    if review is None:
        start_d, end_d = week_date_range(week_number, year)
        rw = db.execute(
            select(RoadmapWeek).where(
                RoadmapWeek.year == year, RoadmapWeek.week_number == week_number
            )
        ).scalar_one_or_none()
        review = WeeklyReview(
            year=year,
            week_number=week_number,
            week_id=rw.id if rw else None,
            start_date=start_d,
            end_date=end_d,
        )
        db.add(review)
        db.flush()

    data = payload.model_dump(exclude_unset=True)
    if "targets" in data and data["targets"] is not None:
        review.targets_json = json.dumps(data.pop("targets"))
    for field, val in data.items():
        setattr(review, field, val)

    db.commit()
    return get_weekly_report(db, week_number=week_number, year=year)
