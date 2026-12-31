from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.study_session import StudySession


def update_study_session_status(
    db: Session,
    session_id: int,
    status: str
):
    allowed_statuses = ["started", "completed", "skipped"]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid status"
        )

    session = (
        db.query(StudySession)
        .filter(StudySession.id == session_id)
        .first()
    )

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Study session not found"
        )

    session.status = status

    if status == "completed":
        session.is_completed = True
        session.completed_at = datetime.now()
    else:
        session.is_completed = False
        session.completed_at = None

    db.commit()
    db.refresh(session)

    return {
        "session_id": session.id,
        "status": session.status,
        "is_completed": session.is_completed,
        "completed_at": session.completed_at
    }