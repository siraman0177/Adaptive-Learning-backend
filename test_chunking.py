from app.services.chunking_service import chunk_text

text = """
Machine learning is a branch of artificial intelligence.

It enables computers to learn patterns from data.

Deep learning uses neural networks with multiple layers.
"""

chunks = chunk_text(text)

print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks):
    print(f"\nChunk {i + 1}:")
    print(chunk)