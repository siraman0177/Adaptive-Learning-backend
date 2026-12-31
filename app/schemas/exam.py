from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ExamCreate(BaseModel):
    name: str
    exam_date: Optional[datetime] = None
    syllabus: Optional[str] = None


class ExamResponse(BaseModel):
    id: int
    name: str
    exam_date: Optional[datetime] = None
    syllabus: Optional[str] = None

    class Config:
        from_attributes = True