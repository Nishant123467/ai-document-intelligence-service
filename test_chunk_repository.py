from app.db.database import SessionLocal

# IMPORTANT: import Document first
from app.models.document import Document
from app.models.document_chunk import DocumentChunk

from app.repositories.document_chunk_repository import (
    DocumentChunkRepository
)


db = SessionLocal()

repository = DocumentChunkRepository()


chunk = DocumentChunk(
    document_id=6,
    chunk_index=99,
    content="Test chunk for repository."
)

created = repository.create(
    db,
    chunk
)

print("Created:")
print({
    "id": created.id,
    "document_id": created.document_id,
    "chunk_index": created.chunk_index,
    "content": created.content
})


result = repository.get_by_id(
    db,
    created.id
)

print("\nGet by ID:")
print({
    "id": result.id,
    "document_id": result.document_id,
    "chunk_index": result.chunk_index,
    "content": result.content
})


chunks = repository.get_by_document_id(
    db,
    6
)

print("\nChunks for document 6:")

for chunk in chunks:

    print({
        "id": chunk.id,
        "document_id": chunk.document_id,
        "chunk_index": chunk.chunk_index,
        "content": chunk.content
    })


db.close()