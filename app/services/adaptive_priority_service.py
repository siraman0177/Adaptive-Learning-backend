
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.study_session import StudySession
from app.services.recommendation_service import (
    generate_study_recommendations
)


def get_adaptive_topic_priorities(
    db: Session,
    exam_id: int
) -> dict:

    # 1. Get topic performance from mock tests
    result = generate_study_recommendations(
        db=db,
        exam_id=exam_id
    )

    topics = result["recommendations"]

    # 2. Fetch all study sessions for the exam
    sessions = db.query(StudySession).filter(
        StudySession.exam_id == exam_id
    ).all()

    today = datetime.now().date()

    # 3. Analyze session history topic-wise
    topic_stats = {}

    for session in sessions:

        topic = session.topic

        if topic not in topic_stats:
            topic_stats[topic] = {
                "pending": 0,
                "overdue": 0,
                "completed": 0,
                "last_completed": None
            }

        stats = topic_stats[topic]

        if session.is_completed:

            stats["completed"] += 1

            if session.completed_at:

                completed_date = session.completed_at.date()

                if (
                    stats["last_completed"] is None
                    or completed_date > stats["last_completed"]
                ):
                    stats["last_completed"] = completed_date

        else:

            stats["pending"] += 1

            if session.scheduled_date < today:
                stats["overdue"] += 1

    # 4. Calculate adaptive priority
    prioritized_topics = []

    for item in topics:

        topic_name = item["topic"]
        accuracy = item["accuracy"]

        stats = topic_stats.get(
            topic_name,
            {
                "pending": 0,
                "overdue": 0,
                "completed": 0,
                "last_completed": None
            }
        )

        # Weak topics receive higher priority
        weakness_score = max(
            0,
            min(100, 100 - accuracy)
        )

        # Overdue sessions matter more than normal pending sessions
        overdue_score = min(
            stats["overdue"] * 15,
            30
        )

        pending_score = min(
            stats["pending"] * 5,
            15
        )

        # Topics not revised recently receive a modest boost
        recency_score = 0

        if stats["last_completed"] is None:

            recency_score = 10

        else:

            days_since_revision = (
                today - stats["last_completed"]
            ).days

            if days_since_revision >= 7:
                recency_score = 15

            elif days_since_revision >= 3:
                recency_score = 10

            elif days_since_revision >= 1:
                recency_score = 5

        # Final score
        priority_score = (
            weakness_score * 0.65
            + overdue_score
            + pending_score
            + recency_score
        )

        priority_score = min(
            100,
            round(priority_score, 2)
        )

        if priority_score >= 70:
            priority = "High"

        elif priority_score >= 40:
            priority = "Medium"

        else:
            priority = "Low"

        prioritized_topics.append({
            "topic": topic_name,
            "accuracy": accuracy,
            "completed_sessions": stats["completed"],
            "pending_sessions": stats["pending"],
            "overdue_sessions": stats["overdue"],
            "last_completed": (
                stats["last_completed"].isoformat()
                if stats["last_completed"]
                else None
            ),
            "weakness_score": round(weakness_score, 2),
            "priority_score": priority_score,
            "priority": priority
        })

    # 5. Highest priority first
    prioritized_topics.sort(
        key=lambda item: item["priority_score"],
        reverse=True
    )

    return {
        "exam_id": exam_id,
        "total_topics": len(prioritized_topics),
        "topics": prioritized_topics
    }
