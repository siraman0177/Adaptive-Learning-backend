
from pinecone import Pinecone
from app.config import settings
from app.services.embedding_service import generate_embedding

INDEX_NAME = "adaptive-learning"

pc = Pinecone(api_key=settings.PINECONE_API_KEY)

index = pc.Index(INDEX_NAME)


def store_chunk(
    chunk_id: str,
    text: str,
    document_id: int
):
    embedding = generate_embedding(text)

    index.upsert(
        vectors=[
            {
                "id": chunk_id,
                "values": embedding,
                "metadata": {
                    "text": text,
                    "document_id": document_id
                }
            }
        ]
    )

    return {
        "chunk_id": chunk_id,
        "status": "stored"
    }
