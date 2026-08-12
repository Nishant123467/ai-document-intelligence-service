from app.db.database import SessionLocal
from app.services.document_service import DocumentService
from app.schemas.document import DocumentCreate, DocumentUpdate
from app.services.vector_store import VectorStore


db = SessionLocal()

service = DocumentService()


# =========================================================
# STEP 1: CREATE DOCUMENT
# =========================================================

document = service.create_document(
    db,
    DocumentCreate(
        title="Update Test",
        category="medical",
        description="Testing document update",
        content=(
            "Patient has diabetes. "
            "Patient has hypertension."
        )
    )
)

print("\nCreated document:")
print("ID:", document.id)
print("Title:", document.title)


# =========================================================
# STEP 2: CHECK INITIAL CHUNKS
# =========================================================

chunks = service.chunk_repository.get_by_document_id(
    db,
    document.id
)

print("\nInitial chunks:")

for chunk in chunks:

    print({
        "id": chunk.id,
        "document_id": chunk.document_id,
        "chunk_index": chunk.chunk_index,
        "content": chunk.content
    })


# =========================================================
# STEP 3: CHECK INITIAL FAISS
# =========================================================

vector_store = VectorStore()

print("\nInitial FAISS vectors:")
print(vector_store.index.ntotal)

print("Chunk IDs:")
print(vector_store.chunk_ids)


# =========================================================
# STEP 4: UPDATE DOCUMENT CONTENT
# =========================================================

updated_document = service.update_document(
    db,
    document.id,
    DocumentUpdate(
        content=(
            "Patient has asthma. "
            "Patient has high cholesterol."
        )
    )
)

print("\nUpdated document:")
print("ID:", updated_document.id)
print("Content:", updated_document.content)


# =========================================================
# STEP 5: CHECK NEW CHUNKS
# =========================================================

new_chunks = (
    service.chunk_repository.get_by_document_id(
        db,
        document.id
    )
)

print("\nNew chunks:")

for chunk in new_chunks:

    print({
        "id": chunk.id,
        "document_id": chunk.document_id,
        "chunk_index": chunk.chunk_index,
        "content": chunk.content
    })


# =========================================================
# STEP 6: CHECK FAISS AFTER UPDATE
# =========================================================

vector_store = VectorStore()

print("\nFAISS vectors after update:")
print(vector_store.index.ntotal)

print("Chunk IDs after update:")
print(vector_store.chunk_ids)


db.close()