import json

from sqlalchemy.orm import Session

from app.models.mock_test import MockTest
from app.models.mock_attempt import MockAttempt


def evaluate_mock_test(
    db: Session,
    mock_test_id: int,
    student_answers: dict
) -> dict:

    # 1. Get mock test
    mock_test = db.query(MockTest).filter(
        MockTest.id == mock_test_id
    ).first()

    if not mock_test:
        raise ValueError("Mock test not found")

    # 2. Load questions
    questions = json.loads(mock_test.questions)

    # 3. Evaluate answers
    score = 0

    for index, question in enumerate(questions):

        correct_answer = question["correct_answer"]

        student_answer = student_answers.get(
            str(index)
        )

        if student_answer == correct_answer:
            score += 1

    # 4. Save attempt
    attempt = MockAttempt(
        mock_test_id=mock_test_id,
        answers=json.dumps(student_answers),
        score=score,
        total_questions=len(questions)
    )

    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    # 5. Return results
    return {
        "attempt_id": attempt.id,
        "mock_test_id": mock_test_id,
        "score": score,
        "total_questions": len(questions),
        "percentage": round(
            (score / len(questions)) * 100,
            2
        )
    }