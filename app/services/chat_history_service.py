from sqlalchemy.orm import Session

from app.models.chat import ChatSession, ChatMessage


def create_chat_session(db: Session, exam_id: int, title: str = None):

    session = ChatSession(
        exam_id=exam_id,
        title=title
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return session


def save_message(
    db: Session,
    session_id: int,
    role: str,
    content: str
):

    message = ChatMessage(
        session_id=session_id,
        role=role,
        content=content
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def get_chat_history(db: Session, session_id: int):

    return (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
        .all()
    )