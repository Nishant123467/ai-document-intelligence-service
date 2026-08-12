from app.services.embedding_service import EmbeddingService


service = EmbeddingService()

text = """
Patient has Type 2 diabetes.
The patient also has hypertension.
Blood pressure is 150/95.
Blood glucose level is elevated.
"""

embedding = service.generate_embedding(text)

print("Embedding dimensions:", len(embedding))
print("First 10 values:", embedding[:10])