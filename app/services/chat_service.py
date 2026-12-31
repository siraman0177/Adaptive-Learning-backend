from sqlalchemy.orm import Session

from app.services.retrieval_service import retrieve_chunks
from app.services.answer_generation_service import generate_answer
from app.services.chat_history_service import (
    create_chat_session,
    save_message,
    get_chat_history
)


def ask_question(
    db: Session,
    question: str,
    exam_id: int,
    session_id: int = None
) -> dict:

    # 1. Create a new session if needed
    if session_id is None:
        chat_session = create_chat_session(
            db=db,
            exam_id=exam_id,
            title=question[:100]
        )
        session_id = chat_session.id

    # 2. Get previous conversation messages
    history_messages = get_chat_history(
        db=db,
        session_id=session_id
    )

    chat_history = [
        {
            "role": message.role,
            "content": message.content
        }
        for message in history_messages
    ]

    # 3. Save current user question
    save_message(
        db=db,
        session_id=session_id,
        role="user",
        content=question
    )

    # 4. Retrieve relevant document chunks
    chunks = retrieve_chunks(question, top_k=5)

    # 5. Generate answer with conversation history
    answer = generate_answer(
        question=question,
        context_chunks=chunks,
        chat_history=chat_history
    )

    # 6. Save assistant answer
    save_message(
        db=db,
        session_id=session_id,
        role="assistant",
        content=answer
    )

    # 7. Return response
    return {
        "question": question,
        "answer": answer,
        "session_id": session_id,
        "sources": [
            {
                "document_id": chunk["document_id"],
                "score": chunk["score"]
            }
            for chunk in chunks
        ]
    }