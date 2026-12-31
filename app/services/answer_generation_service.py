import ollama

LLM_MODEL = "llama3:8b"


def generate_answer(
    question: str,
    context_chunks: list[dict],
    chat_history: list[dict] = None
) -> str:

    context = "\n\n".join(
        chunk["text"] for chunk in context_chunks
    )

    history = ""

    if chat_history:
        history = "\n".join(
            f'{message["role"]}: {message["content"]}'
            for message in chat_history
        )

    prompt = f"""
You are an AI exam preparation assistant.

Use the retrieved document context and conversation history
to answer the user's question.

Rules:
- Use the provided document context as your primary source.
- Use conversation history to understand follow-up questions.
- If the answer is not available in context, say so.
- Explain concepts clearly for a student.
- Do not invent facts.

Conversation History:
{history}

Retrieved Context:
{context}

Current Question:
{question}

Answer:
"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]