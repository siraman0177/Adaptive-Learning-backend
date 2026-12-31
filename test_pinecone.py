from pinecone import Pinecone
from app.config import settings

pc = Pinecone(api_key=settings.PINECONE_API_KEY)

indexes = pc.list_indexes()

print("Successfully connected to Pinecone!")
print(indexes)