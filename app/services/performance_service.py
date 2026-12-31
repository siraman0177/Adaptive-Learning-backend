from sqlalchemy.orm import Session

from app.models.mock_attempt import MockAttempt
from app.models.mock_test import MockTest


def get_exam_performance(
    db: Session,
    exam_id: int
) -> dict:

    # 1. Get all mock tests for this exam
    mock_tests = db.query(MockTest).filter(
        MockTest.exam_id == exam_id
    ).all()

    mock_test_ids = [
        test.id for test in mock_tests
    ]

    # 2. Get all attempts for these tests
    attempts = db.query(MockAttempt).filter(
        MockAttempt.mock_test_id.in_(mock_test_ids)
    ).all()

    if not attempts:
        return {
            "exam_id": exam_id,
            "total_attempts": 0,
            "average_percentage": 0,
            "best_percentage": 0,
            "latest_percentage": 0
        }

    # 3. Calculate percentages
    percentages = [
        (attempt.score / attempt.total_questions) * 100
        for attempt in attempts
        if attempt.total_questions > 0
    ]

    # 4. Calculate performance statistics
    average_percentage = sum(percentages) / len(percentages)

    best_percentage = max(percentages)

    latest_attempt = max(
        attempts,
        key=lambda attempt: attempt.submitted_at
    )

    latest_percentage = (
        latest_attempt.score /
        latest_attempt.total_questions
    ) * 100

    # 5. Return analytics
    return {
        "exam_id": exam_id,
        "total_attempts": len(attempts),
        "average_percentage": round(average_percentage, 2),
        "best_percentage": round(best_percentage, 2),
        "latest_percentage": round(latest_percentage, 2)
    }