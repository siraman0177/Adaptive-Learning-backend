
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.study_progress_service import get_study_progress

router = APIRouter(
    prefix="/study-progress",
    tags=["Study Progress"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


@router.get("/exam/{exam_id}")
def study_progress_dashboard(
    exam_id: int,
    db: Session = Depends(get_db)
):
    return get_study_progress(
        db=db,
        exam_id=exam_id
    )
