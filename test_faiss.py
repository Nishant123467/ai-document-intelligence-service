from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore

embedding_service = EmbeddingService()
vector_store = VectorStore()

query = "Which document talks about diabetes?"

embedding = embedding_service.generate_embedding(query)

results = vector_store.search(
    embedding,
    top_k=10
)

print("Search results:")
for result in results:
    print(result)