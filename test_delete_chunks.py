from app.db.database import SessionLocal
from app.repositories.document_chunk_repository import DocumentChunkRepository
from app.models.document import Document
from app.models.document_chunk import DocumentChunk

from app.db.database import SessionLocal
from app.repositories.document_chunk_repository import DocumentChunkRepository


db = SessionLocal()

repository = DocumentChunkRepository()

chunk_ids = repository.delete_by_document_id(
    db,
    document_id=7
)

print("Deleted chunk IDs:", chunk_ids)

db.close()