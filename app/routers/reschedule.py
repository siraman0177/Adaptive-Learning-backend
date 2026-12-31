
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.reschedule_service import (
    reschedule_pending_sessions
)

router = APIRouter(
    prefix="/reschedule",
    tags=["Study Session Rescheduling"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


@router.post("/exam/{exam_id}")
def reschedule_exam_sessions(
    exam_id: int,
    daily_study_minutes: int = Query(
        default=180,
        ge=30,
        le=720
    ),
    db: Session = Depends(get_db)
):

    return reschedule_pending_sessions(
        db=db,
        exam_id=exam_id,
        daily_study_minutes=daily_study_minutes
    )
