from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal

from app.services.performance_service import get_exam_performance
from app.services.weak_topic_service import get_weak_topics
from app.services.recommendation_service import generate_study_recommendations

router = APIRouter(
    prefix="/performance",
    tags=["Performance Analytics"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/exam/{exam_id}")
def exam_performance(
    exam_id: int,
    db: Session = Depends(get_db)
):
    return get_exam_performance(
        db=db,
        exam_id=exam_id
    )
    
@router.get("/exam/{exam_id}/weak-topics")
def weak_topics(
    exam_id: int,
    db: Session = Depends(get_db)
):
    return get_weak_topics(db=db, exam_id=exam_id)


@router.get("/exam/{exam_id}/recommendations")
def exam_recommendations(
    exam_id: int,
    db: Session = Depends(get_db)
):
    return generate_study_recommendations(
        db=db,
        exam_id=exam_id
    )