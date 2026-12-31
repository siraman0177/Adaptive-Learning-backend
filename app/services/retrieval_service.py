
from pinecone import Pinecone

from app.config import settings
from app.services.embedding_service import generate_embedding


INDEX_NAME = "adaptive-learning"

pc = Pinecone(api_key=settings.PINECONE_API_KEY)
index = pc.Index(INDEX_NAME)


def retrieve_chunks(
    query: str,
    top_k: int = 5
) -> list[dict]:

    # 1. Convert user's question into an embedding
    query_embedding = generate_embedding(query)

    # 2. Search Pinecone for similar vectors
    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True
    )

    # 3. Extract relevant text and metadata
    retrieved_chunks = []

    for match in results["matches"]:
        retrieved_chunks.append({
            "text": match["metadata"].get("text", ""),
            "document_id": match["metadata"].get("document_id"),
            "score": match["score"]
        })

    # 4. Return retrieved chunks
    return retrieved_chunks
