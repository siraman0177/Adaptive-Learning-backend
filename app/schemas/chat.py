from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ChatRequest(BaseModel):
    question: str
    exam_id: int
    session_id: Optional[int] = None


class ChatResponse(BaseModel):
    question: str
    answer: str
    session_id: int
    sources: list[dict]
    
    
class ChatMessageResponse(BaseModel):
    id: int
    role: str
    content: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True    