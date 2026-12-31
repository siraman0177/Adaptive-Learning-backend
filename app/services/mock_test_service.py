import json
import ollama
import re
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.mock_test import MockTest
from app.models.exam import Exam
from app.services.retrieval_service import retrieve_chunks

LLM_MODEL = "llama3:8b"


def parse_mock_response(content: str, num_questions: int) -> dict:

    # Remove Markdown code fences if the LLM adds them
    content = re.sub(r"```json\s*", "", content)
    content = re.sub(r"```\s*", "", content)

    try:
        mock_data = json.loads(content)

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="LLM returned invalid JSON"
        )

    # Validate response structure
    if not isinstance(mock_data, dict):
        raise HTTPException(
            status_code=500,
            detail="Invalid mock test structure"
        )

    if "title" not in mock_data or "questions" not in mock_data:
        raise HTTPException(
            status_code=500,
            detail="Mock test is missing required fields"
        )

    questions = mock_data["questions"]

    if not isinstance(questions, list):
        raise HTTPException(
            status_code=500,
            detail="Questions must be a list"
        )

    if len(questions) != num_questions:
        raise HTTPException(
            status_code=500,
            detail=f"Expected {num_questions} questions, got {len(questions)}"
        )

    # Validate individual questions
    for question in questions:

        required_fields = [
            "question",
            "topic",
            "type",
            "options",
            "correct_answer",
            "explanation"
        ]

        for field in required_fields:
            if field not in question:
                raise HTTPException(
                    status_code=500,
                    detail=f"Question missing field: {field}"
                )

        if question["correct_answer"] not in question["options"]:
            raise HTTPException(
                status_code=500,
                detail="Correct answer must match one of the options"
            )

    return mock_data


def generate_valid_mock(prompt: str, num_questions: int) -> dict:

    for attempt in range(3):

        response = ollama.chat(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        try:
            mock_data = parse_mock_response(
                content=response["message"]["content"],
                num_questions=num_questions
            )

            return mock_data

        except HTTPException:
            if attempt == 2:
                raise

    raise HTTPException(
        status_code=500,
        detail="Mock generation failed"
    )


def generate_mock_test(
    db: Session,
    exam_id: int,
    num_questions: int = 10
) -> dict:

    # 1. Get exam details
    exam = db.query(Exam).filter(
        Exam.id == exam_id
    ).first()

    if not exam:
        raise ValueError("Exam not found")

    # 2. Retrieve relevant study material
    query = f"Important topics and previous year questions for {exam.name}"
    chunks = retrieve_chunks(query, top_k=10)

    context = "\n\n".join(
        chunk["text"] for chunk in chunks
    )

    # 3. Ask Ollama to generate questions
    prompt = f"""
You are an expert exam question paper generator.

Generate {num_questions} exam practice questions based on the provided syllabus and study material.

Exam:
{exam.name}

Syllabus:
{exam.syllabus}

Study Material:
{context}

Return ONLY valid JSON using this structure:

{{
    "title": "Mock Test",
    "questions": [
        {{
            "question": "Question text",
            "topic": "Specific syllabus topic",
            "type": "MCQ",
            "options": ["A", "B", "C", "D"],
            "correct_answer": "A",
            "explanation": "Explanation"
        }}
    ]
}}

Rules:
- Generate questions only from the supplied context.
- Do not invent syllabus topics.
- Include exactly {num_questions} questions.
- Every question must have a "topic" field.
- Topic must identify the specific concept tested.
- Use consistent topic names across questions.
- Ensure the correct answer matches one of the options.
- Return valid JSON only, without Markdown code fences.
"""

    # 4. Generate and validate mock with automatic retries
    mock_data = generate_valid_mock(
        prompt=prompt,
        num_questions=num_questions
    )

    # 5. Save mock test to PostgreSQL
    mock_test = MockTest(
        exam_id=exam_id,
        title=mock_data["title"],
        questions=json.dumps(mock_data["questions"])
    )

    db.add(mock_test)
    db.commit()
    db.refresh(mock_test)

    # 6. Return generated mock test
    return {
        "mock_test_id": mock_test.id,
        "exam_id": exam_id,
        "title": mock_test.title,
        "questions": mock_data["questions"]
    }