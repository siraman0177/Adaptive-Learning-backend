from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import ask_question

from app.schemas.chat import ChatMessageResponse
from app.services.chat_history_service import get_chat_history

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/ask", response_model=ChatResponse)
def ask(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    result = ask_question(
        db=db,
        question=request.question,
        exam_id=request.exam_id,
        session_id=request.session_id
    )

    return result

@router.get(
    "/history/{session_id}",
    response_model=list[ChatMessageResponse]
)
def fetch_chat_history(
    session_id: int,
    db: Session = Depends(get_db)
):
    messages = get_chat_history(
        db=db,
        session_id=session_id
    )

    return messages