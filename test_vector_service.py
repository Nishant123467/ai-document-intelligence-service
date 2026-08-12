from app.services.vector_service import VectorService


vector_service = VectorService()

text = """
Patient has Type 2 diabetes.
The patient also has hypertension.
Blood pressure is 150/95.
Blood glucose level is elevated.
"""

vector_service.add_document(
    document_id=100,
    text=text
)

print("Document embedding stored successfully.")