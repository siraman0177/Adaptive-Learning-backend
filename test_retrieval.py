from app.services.retrieval_service import retrieve_chunks

question = "What are the important topics in deep learning?"

results = retrieve_chunks(
    query=question,
    top_k=5
)

for i, result in enumerate(results, start=1):
    print(f"\n--- Result {i} ---")
    print("Document ID:", result["document_id"])
    print("Similarity Score:", result["score"])
    print("Text:", result["text"])