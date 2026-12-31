
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import SessionLocal
from app.services.adaptive_plan_service import generate_adaptive_plan

router = APIRouter(
    prefix="/adaptive-plan",
    tags=["Adaptive Study Plan"]
)


class AdaptivePlanRequest(BaseModel):
    exam_id: int
    daily_study_minutes: int = 180


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/exam/{exam_id}")
def get_adaptive_plan(
    exam_id: int,
    daily_study_minutes: int = Query(
        default=180,
        ge=30,
        le=720
    ),
    db: Session = Depends(get_db)
):
    return generate_adaptive_plan(
        db=db,
        exam_id=exam_id,
        daily_study_minutes=daily_study_minutes
    )


@router.post("/regenerate")
def regenerate_adaptive_plan(
    request: AdaptivePlanRequest,
    db: Session = Depends(get_db)
):
    return generate_adaptive_plan(
        db=db,
        exam_id=request.exam_id,
        daily_study_minutes=request.daily_study_minutes
    )
