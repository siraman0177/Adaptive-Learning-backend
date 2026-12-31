from app.services.chunking_service import chunk_text
from app.services.vector_Storage_service import store_chunk


def process_document(document_id: int, extracted_text: str):

    chunks = chunk_text(extracted_text)

    for i, chunk in enumerate(chunks):
        chunk_id = f"doc_{document_id}_chunk_{i}"

        store_chunk(
            chunk_id=chunk_id,
            text=chunk,
            document_id=document_id
        )

    return {
        "document_id": document_id,
        "total_chunks": len(chunks),
        "status": "processed"
    }