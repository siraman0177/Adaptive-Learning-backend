from sqlalchemy.orm import Session

from app.services.weak_topic_service import get_weak_topics


def generate_study_recommendations(
    db: Session,
    exam_id: int
) -> dict:

    weak_topics = get_weak_topics(
        db=db,
        exam_id=exam_id
    )

    recommendations = []

    for topic_data in weak_topics:

        topic = topic_data["topic"]
        accuracy = topic_data["accuracy"]

        if accuracy < 40:
            priority = "High"
            action = "Relearn the concepts and solve basic practice questions."

        elif accuracy < 60:
            priority = "Medium"
            action = "Revise the concepts and solve more practice questions."

        elif accuracy < 80:
            priority = "Low"
            action = "Practice advanced questions and revise mistakes."

        else:
            priority = "Good"
            action = "Maintain proficiency with occasional revision."

        recommendations.append({
            "topic": topic,
            "accuracy": accuracy,
            "priority": priority,
            "recommended_action": action
        })

    high_priority_topics = [
        item["topic"]
        for item in recommendations
        if item["priority"] == "High"
    ]

    return {
        "exam_id": exam_id,
        "total_topics_analyzed": len(recommendations),
        "high_priority_topics": high_priority_topics,
        "recommendations": recommendations
    }