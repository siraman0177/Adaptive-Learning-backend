from pydantic import BaseModel


class MockTestRequest(BaseModel):
    exam_id: int
    num_questions: int = 10


class MockTestResponse(BaseModel):
    mock_test_id: int
    exam_id: int
    title: str
    questions: list[dict]