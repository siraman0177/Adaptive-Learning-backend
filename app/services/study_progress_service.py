
from sqlalchemy.orm import Session

from app.models.exam import Exam
from app.models.study_session import StudySession


def get_study_progress(
    db: Session,
    exam_id: int
) -> dict:

    # 1. Verify exam exists
    exam = db.query(Exam).filter(
        Exam.id == exam_id
    ).first()

    if not exam:
        raise ValueError("Exam not found")

    # 2. Fetch all study sessions for this exam
    sessions = db.query(StudySession).filter(
        StudySession.exam_id == exam_id
    ).order_by(
        StudySession.scheduled_date
    ).all()

    # 3. Calculate overall statistics
    total_sessions = len(sessions)

    completed_sessions = [
        session for session in sessions
        if session.is_completed
    ]

    pending_sessions = [
        session for session in sessions
        if not session.is_completed
    ]

    completed_count = len(completed_sessions)
    pending_count = len(pending_sessions)

    completion_percentage = (
        round((completed_count / total_sessions) * 100, 2)
        if total_sessions > 0
        else 0
    )

    # 4. Calculate study time
    total_planned_minutes = sum(
        session.duration_minutes
        for session in sessions
    )

    completed_minutes = sum(
        session.duration_minutes
        for session in completed_sessions
    )

    pending_minutes = sum(
        session.duration_minutes
        for session in pending_sessions
    )

    # 5. Calculate daily progress
    daily_progress = {}

    for session in sessions:

        date = session.scheduled_date.isoformat()

        if date not in daily_progress:

            daily_progress[date] = {
                "date": date,
                "total_sessions": 0,
                "completed_sessions": 0,
                "planned_minutes": 0,
                "completed_minutes": 0
            }

        daily_progress[date]["total_sessions"] += 1

        daily_progress[date]["planned_minutes"] += (
            session.duration_minutes
        )

        if session.is_completed:

            daily_progress[date]["completed_sessions"] += 1

            daily_progress[date]["completed_minutes"] += (
                session.duration_minutes
            )

    # 6. Return dashboard data
    return {
        "exam_id": exam.id,
        "exam_name": exam.name,
        "total_sessions": total_sessions,
        "completed_sessions": completed_count,
        "pending_sessions": pending_count,
        "completion_percentage": completion_percentage,
        "total_planned_minutes": total_planned_minutes,
        "completed_minutes": completed_minutes,
        "pending_minutes": pending_minutes,
        "daily_progress": list(daily_progress.values())
    }
