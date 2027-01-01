from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.review import MonthlyReview
from app.models.roadmap import RoadmapPhase
from app.schemas.review import MonthlyReportOut, MonthlyReviewUpdate
from app.services.review_service import get_monthly_report

router = APIRouter(prefix="/api/monthly", tags=["Monthly Goals"])


@router.get("")
def list_months(year: int = 2027, db: Session = Depends(get_db)):
    return [get_monthly_report(db, month_number=m, year=year) for m in range(1, 13)]


@router.get("/{month_number}", response_model=MonthlyReportOut)
def read_month_report(month_number: int, year: int = 2027, db: Session = Depends(get_db)):
    if not 1 <= month_number <= 12:
        raise HTTPException(status_code=422, detail="month_number must be between 1 and 12")
    try:
        return get_monthly_report(db, month_number=month_number, year=year)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.put("/{month_number}", response_model=MonthlyReportOut)
@router.patch("/{month_number}", response_model=MonthlyReportOut)
def update_month_review(
    month_number: int,
    payload: MonthlyReviewUpdate,
    year: int = 2027,
    db: Session = Depends(get_db),
):
    if not 1 <= month_number <= 12:
        raise HTTPException(status_code=422, detail="month_number must be between 1 and 12")

    review = db.execute(
        select(MonthlyReview).where(
            MonthlyReview.year == year, MonthlyReview.month_number == month_number
        )
    ).scalar_one_or_none()
    if review is None:
        phase = db.execute(
            select(RoadmapPhase).where(
                RoadmapPhase.year == year, RoadmapPhase.month_number == month_number
            )
        ).scalar_one_or_none()
        if not phase:
            raise HTTPException(status_code=404, detail="Month phase not found")
        review = MonthlyReview(year=year, month_number=month_number, phase_id=phase.id)
        db.add(review)
        db.flush()

    data = payload.model_dump(exclude_unset=True)
    for field, val in data.items():
        setattr(review, field, val)

    # Two-way sync: updating Monthly Goals main_objectives updates the 365-Day Roadmap phase subtitle
    if "main_objectives" in data:
        phase = db.execute(
            select(RoadmapPhase).where(
                RoadmapPhase.year == year, RoadmapPhase.month_number == month_number
            )
        ).scalar_one_or_none()
        if phase is not None:
            phase.subtitle = (data["main_objectives"] or "").strip()[:255] or None

    db.commit()
    return get_monthly_report(db, month_number=month_number, year=year)
