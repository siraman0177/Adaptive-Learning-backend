
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.exam import Exam
from app.models.study_session import StudySession


def reschedule_pending_sessions(
    db: Session,
    exam_id: int,
    daily_study_minutes: int = 180
) -> dict:

    # 1. Find exam
    exam = db.query(Exam).filter(
        Exam.id == exam_id
    ).first()

    if not exam:
        raise ValueError("Exam not found")

    if daily_study_minutes < 30 or daily_study_minutes > 720:
        raise ValueError(
            "Daily study time must be between 30 and 720 minutes"
        )

    # 2. Find unfinished sessions
    pending_sessions = db.query(StudySession).filter(
        StudySession.exam_id == exam_id,
        StudySession.is_completed == False
    ).order_by(
        StudySession.priority,
        StudySession.scheduled_date
    ).all()

    # 3. Calculate available days
    today = datetime.now().date()

    if exam.exam_date:
        days_remaining = max(
            1,
            (exam.exam_date.date() - today).days
        )
    else:
        days_remaining = 7

    # 4. Prepare daily time allocation
    daily_minutes = [0] * days_remaining

    rescheduled_count = 0

    # 5. Distribute pending sessions
    for session in pending_sessions:

        duration = session.duration_minutes

        # Find a day with sufficient available time
        for day_index in range(days_remaining):

            if (
                daily_minutes[day_index] + duration
                <= daily_study_minutes
            ):

                new_date = today + timedelta(
                    days=day_index
                )

                session.scheduled_date = new_date

                daily_minutes[day_index] += duration

                rescheduled_count += 1

                break

    # 6. Save changes without deleting sessions
    db.commit()

    # 7. Return schedule summary
    return {
        "exam_id": exam_id,
        "exam_name": exam.name,
        "days_remaining": days_remaining,
        "daily_study_minutes": daily_study_minutes,
        "pending_sessions": len(pending_sessions),
        "rescheduled_sessions": rescheduled_count,
        "daily_schedule": [
            {
                "day": index + 1,
                "date": (
                    today + timedelta(days=index)
                ).isoformat(),
                "allocated_minutes": minutes
            }
            for index, minutes in enumerate(daily_minutes)
        ]
    }
