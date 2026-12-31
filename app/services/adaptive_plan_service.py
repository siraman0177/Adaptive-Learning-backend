
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.exam import Exam
from app.models.study_session import StudySession

from app.services.adaptive_priority_service import (
    get_adaptive_topic_priorities
)


def generate_adaptive_plan(
    db: Session,
    exam_id: int,
    daily_study_minutes: int = 180
) -> dict:

    # 1. Fetch exam
    exam = db.query(Exam).filter(
        Exam.id == exam_id
    ).first()

    if not exam:
        raise ValueError("Exam not found")

    if daily_study_minutes < 30 or daily_study_minutes > 720:
        raise ValueError(
            "Daily study time must be between 30 and 720 minutes"
        )

    # 2. Get adaptive topic priorities
    priority_result = get_adaptive_topic_priorities(
        db=db,
        exam_id=exam_id
    )

    topics = priority_result["topics"]

    # 3. Calculate available days
    today = datetime.now().date()

    if exam.exam_date:
        days_remaining = max(
            1,
            (exam.exam_date.date() - today).days
        )
    else:
        days_remaining = 7

    # 4. Create daily schedules
    daily_plans = []

    for day in range(days_remaining):

        study_date = today + timedelta(days=day)

        daily_plans.append({
            "day": day + 1,
            "date": study_date.isoformat(),
            "sessions": [],
            "total_minutes": 0
        })

    # 5. Schedule sessions within daily limits
    def add_session(
        preferred_day: int,
        topic_name: str,
        accuracy,
        priority: str,
        duration: int,
        task: str
    ):

        for day_index in range(
            preferred_day,
            days_remaining
        ):

            selected_day = daily_plans[day_index]

            remaining_minutes = (
                daily_study_minutes
                - selected_day["total_minutes"]
            )

            if remaining_minutes >= duration:

                selected_day["sessions"].append({
                    "topic": topic_name,
                    "accuracy": accuracy,
                    "priority": priority,
                    "duration_minutes": duration,
                    "task": task
                })

                selected_day["total_minutes"] += duration

                return True

        return False

    # 6. Schedule topics in adaptive priority order
    for index, item in enumerate(topics):

        accuracy = item["accuracy"]
        topic_name = item["topic"]
        priority = item["priority"]

        # Initial study duration
        if accuracy < 40:
            duration = 90
            task = "Relearn fundamentals and solve basic questions"

        elif accuracy < 60:
            duration = 60
            task = "Revise concepts and solve practice questions"

        elif accuracy < 80:
            duration = 40
            task = "Practice advanced questions and review mistakes"

        else:
            duration = 20
            task = "Quick revision to maintain proficiency"

        initial_day = index % days_remaining

        scheduled = add_session(
            preferred_day=initial_day,
            topic_name=topic_name,
            accuracy=accuracy,
            priority=priority,
            duration=duration,
            task=task
        )

        if not scheduled:
            continue

        # 7. Spaced revision sessions
        review_offsets = [1, 3, days_remaining - 1]

        review_days = sorted(set(
            initial_day + offset
            for offset in review_offsets
            if initial_day + offset < days_remaining
        ))

        for review_day in review_days:

            add_session(
                preferred_day=review_day,
                topic_name=topic_name,
                accuracy=accuracy,
                priority=priority,
                duration=30,
                task="Spaced revision and practice questions"
            )

    # 8. Add final revision session
    last_day = daily_plans[-1]

    remaining_minutes = (
        daily_study_minutes - last_day["total_minutes"]
    )

    if remaining_minutes >= 30:

        last_day["sessions"].append({
            "topic": "Full Syllabus Revision",
            "accuracy": None,
            "priority": "High",
            "duration_minutes": 30,
            "task": "Revise important concepts and previous mistakes"
        })

        last_day["total_minutes"] += 30

    # 9. Remove old pending sessions
    db.query(StudySession).filter(
        StudySession.exam_id == exam_id,
        StudySession.is_completed == False
    ).delete(synchronize_session=False)

    # 10. Save new plan
    saved_sessions = []

    for daily_plan in daily_plans:

        scheduled_date = datetime.strptime(
            daily_plan["date"],
            "%Y-%m-%d"
        ).date()

        for session in daily_plan["sessions"]:

            db_session = StudySession(
                exam_id=exam_id,
                topic=session["topic"],
                accuracy=session["accuracy"],
                priority=session["priority"],
                duration_minutes=session["duration_minutes"],
                task=session["task"],
                scheduled_date=scheduled_date,
                is_completed=False
            )

            db.add(db_session)

            saved_sessions.append(
                (session, db_session)
            )

    # 11. Commit
    db.commit()

    # 12. Add database IDs to response
    for session, db_session in saved_sessions:

        db.refresh(db_session)

        session["session_id"] = db_session.id

    # 13. Return plan
    return {
        "exam_id": exam.id,
        "exam_name": exam.name,
        "days_remaining": days_remaining,
        "daily_study_minutes": daily_study_minutes,
        "total_topics": len(topics),
        "total_sessions_saved": len(saved_sessions),
        "daily_plans": daily_plans
    }
