
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.study_session_service import update_study_session_status

router = APIRouter(
    prefix="/study-sessions",
    tags=["Study Sessions"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.patch("/{session_id}/status")
def update_session_status(
    session_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    return update_study_session_status(
        db=db,
        session_id=session_id,
        status=status
    )
