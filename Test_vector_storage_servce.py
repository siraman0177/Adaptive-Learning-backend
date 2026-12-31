from app.services.vector_Storage_service import store_chunk

result = store_chunk(
    chunk_id="test_chunk_1",
    text="Machine learning is a branch of artificial intelligence.",
    document_id=1
)

print(result)