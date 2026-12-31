from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.schemas.mock_test import MockTestRequest, MockTestResponse
from app.services.mock_test_service import generate_mock_test

import json
from app.models.mock_test import MockTest

from app.schemas.mock_attempt import (
    MockAttemptRequest,
    MockAttemptResponse
)
from app.services.mock_scoring_service import evaluate_mock_test


router = APIRouter(
    prefix="/mock-tests",
    tags=["Mock Tests"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/generate", response_model=MockTestResponse)
def create_mock_test(
    request: MockTestRequest,
    db: Session = Depends(get_db)
):
    try:
        result = generate_mock_test(
            db=db,
            exam_id=request.exam_id,
            num_questions=request.num_questions
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))



@router.get("/exam/{exam_id}")
def get_mock_tests(
    exam_id: int,
    db: Session = Depends(get_db)
):
    mock_tests = (
        db.query(MockTest)
        .filter(MockTest.exam_id == exam_id)
        .order_by(MockTest.created_at.desc())
        .all()
    )

    return [
        {
            "mock_test_id": test.id,
            "exam_id": test.exam_id,
            "title": test.title,
            "questions": json.loads(test.questions),
            "created_at": test.created_at
        }
        for test in mock_tests
    ]
    

@router.post("/submit", response_model=MockAttemptResponse)
def submit_mock_test(
    request: MockAttemptRequest,
    db: Session = Depends(get_db)
):
    try:
        result = evaluate_mock_test(
            db=db,
            mock_test_id=request.mock_test_id,
            student_answers=request.answers
        )

        return result

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )