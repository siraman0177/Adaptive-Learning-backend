from pydantic import BaseModel


class MockAttemptRequest(BaseModel):
    mock_test_id: int
    answers: dict[str, str]


class MockAttemptResponse(BaseModel):
    attempt_id: int
    mock_test_id: int
    score: int
    total_questions: int
    percentage: float