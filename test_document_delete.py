
from app.db.database import SessionLocal

from app.schemas.document import DocumentCreate
from app.services.document_service import DocumentService
from app.services.vector_store import VectorStore


db = SessionLocal()

service = DocumentService()
vector_store = VectorStore()


# =========================================================
# 1. Create a document
# =========================================================

document = service.create_document(
    db,
    DocumentCreate(
        title="Delete Test",
        category="Medical",
        description="Testing document deletion",
        content=(
            "Patient has diabetes. "
            "Patient has hypertension. "
            "Blood glucose level is elevated."
        )
    )
)

print("\nCreated document:")
print("ID:", document.id)
print("Title:", document.title)


# =========================================================
# 2. Check chunks
# =========================================================

chunks = service.chunk_repository.get_by_document_id(
    db,
    document.id
)

print("\nCreated chunks:")

for chunk in chunks:
    print({
        "id": chunk.id,
        "document_id": chunk.document_id,
        "chunk_index": chunk.chunk_index,
        "content": chunk.content
    })


# =========================================================
# 3. Check FAISS before deletion
# =========================================================

vector_store = VectorStore()

print("\nFAISS before deletion:")
print("Vectors:", vector_store.index.ntotal)
print("Chunk IDs:", vector_store.chunk_ids)


# =========================================================
# 4. Delete document
# =========================================================

service.delete_document(
    db,
    document.id
)

print("\nDocument deleted successfully.")


# =========================================================
# 5. Check database
# =========================================================

deleted_document = service.repository.get_by_id(
    db,
    document.id
)

print("\nDocument after deletion:")
print(deleted_document)


# =========================================================
# 6. Check chunks after deletion
# =========================================================

remaining_chunks = service.chunk_repository.get_by_document_id(
    db,
    document.id
)

print("\nChunks after deletion:")
print(remaining_chunks)


# =========================================================
# 7. Check FAISS after deletion
# =========================================================

vector_store = VectorStore()

print("\nFAISS after deletion:")
print("Vectors:", vector_store.index.ntotal)
print("Chunk IDs:", vector_store.chunk_ids)


db.close()

