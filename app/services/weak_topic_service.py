import json
from sqlalchemy.orm import Session

from app.models.mock_test import MockTest
from app.models.mock_attempt import MockAttempt


def get_weak_topics(db: Session, exam_id: int):
    mock_tests = db.query(MockTest).filter(
        MockTest.exam_id == exam_id
    ).all()

    topic_stats = {}

    for mock_test in mock_tests:
        questions = json.loads(mock_test.questions)

        attempts = db.query(MockAttempt).filter(
            MockAttempt.mock_test_id == mock_test.id
        ).all()

        for attempt in attempts:
            student_answers = json.loads(attempt.answers)

            for index, question in enumerate(questions):
                topic = question.get("topic", "General")

                if topic not in topic_stats:
                    topic_stats[topic] = {
                        "total": 0,
                        "correct": 0
                    }

                topic_stats[topic]["total"] += 1

                if student_answers.get(str(index)) == question.get(
                    "correct_answer"
                ):
                    topic_stats[topic]["correct"] += 1

    weak_topics = []

    for topic, stats in topic_stats.items():
        accuracy = (
            stats["correct"] / stats["total"]
        ) * 100

        weak_topics.append({
            "topic": topic,
            "accuracy": round(accuracy, 2),
            "total_questions": stats["total"],
            "correct_answers": stats["correct"]
        })

    weak_topics.sort(key=lambda item: item["accuracy"])

    return weak_topics