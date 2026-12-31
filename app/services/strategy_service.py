from sqlalchemy.orm import Session

import ollama

from app.models.strategy import StudyStrategy
from app.models.exam import Exam
from app.services.retrieval_service import retrieve_chunks


LLM_MODEL = "llama3:8b"


def generate_study_strategy(
    db: Session,
    exam_id: int
) -> dict:

    # 1. Get exam details from PostgreSQL
    exam = db.query(Exam).filter(
        Exam.id == exam_id
    ).first()

    if not exam:
        raise ValueError("Exam not found")

    # 2. Retrieve relevant material from Pinecone
    query = f"Important topics, syllabus, previous year questions for {exam.name}"
    chunks = retrieve_chunks(query, top_k=10)

    context = "\n\n".join(
        chunk["text"] for chunk in chunks
    )

    # 3. Prepare prompt for Ollama
    prompt = f"""
You are an expert exam preparation planner.

Create a personalized study strategy based on the student's exam details
and provided study material.

Exam Name:
{exam.name}

Exam Date:
{exam.exam_date}

Syllabus:
{exam.syllabus}

Study Material:
{context}

Create a practical strategy containing:
1. Important topics
2. Topic priority (High, Medium, Low)
3. Recommended study sequence
4. Revision plan
5. Practice and mock test recommendations
6. Daily study plan if the exam date is available

Do not invent syllabus topics.
Clearly mention if the study material is insufficient.
"""

    # 4. Generate strategy using Ollama
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    strategy_text = response["message"]["content"]

    # 5. Save strategy in PostgreSQL
    strategy = StudyStrategy(
        exam_id=exam_id,
        strategy=strategy_text
    )

    db.add(strategy)
    db.commit()
    db.refresh(strategy)

    # 6. Return generated strategy
    return {
        "strategy_id": strategy.id,
        "exam_id": exam_id,
        "strategy": strategy_text
    }
    
def get_exam_strategies(
    db: Session,
    exam_id: int
) -> list[StudyStrategy]:

    strategies = (
        db.query(StudyStrategy)
        .filter(StudyStrategy.exam_id == exam_id)
        .order_by(StudyStrategy.created_at.desc())
        .all()
    )

    return strategies