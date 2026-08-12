from app.db.database import SessionLocal
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.schemas.document import DocumentCreate
from app.services.document_service import DocumentService


db = SessionLocal()

try:

    service = DocumentService()

    data = DocumentCreate(
        title="Diabetes Test",
        category="Medical",
        description="Test document",
        content=(
            "Patient has Type 2 diabetes. "
            "The patient also has hypertension. "
            "Blood pressure is 150/95. "
            "Blood glucose level is elevated."
        )
    )

    document = service.create_document(
        db,
        data
    )

    print("Document created:")
    print(
        document.id,
        document.title
    )

    chunks = (
        db.query(DocumentChunk)
        .filter(
            DocumentChunk.document_id == document.id
        )
        .order_by(
            DocumentChunk.chunk_index
        )
        .all()
    )

    print("\nChunks:")

    for chunk in chunks:

        print({
            "id": chunk.id,
            "document_id": chunk.document_id,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content
        })

finally:

    db.close()