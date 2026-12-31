
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.adaptive_priority_service import (
    get_adaptive_topic_priorities
)

router = APIRouter(
    prefix="/adaptive-priority",
    tags=["Adaptive Topic Priority"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


@router.get("/exam/{exam_id}")
def get_topic_priorities(
    exam_id: int,
    db: Session = Depends(get_db)
):
    return get_adaptive_topic_priorities(
        db=db,
        exam_id=exam_id
    )
