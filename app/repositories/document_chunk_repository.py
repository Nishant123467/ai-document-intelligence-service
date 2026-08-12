
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk


class DocumentChunkRepository:

    # =========================================================
    # CREATE CHUNK
    # =========================================================

    def create(
        self,
        db: Session,
        chunk: DocumentChunk
    ) -> DocumentChunk:

        db.add(chunk)
        db.commit()
        db.refresh(chunk)

        return chunk

    # =========================================================
    # GET CHUNK BY ID
    # =========================================================

    def get_by_id(
        self,
        db: Session,
        chunk_id: int
    ) -> DocumentChunk | None:

        return (
            db.query(DocumentChunk)
            .filter(
                DocumentChunk.id == chunk_id
            )
            .first()
        )

    # =========================================================
    # GET CHUNKS BY DOCUMENT ID
    # =========================================================

    def get_by_document_id(
        self,
        db: Session,
        document_id: int
    ) -> list[DocumentChunk]:

        return (
            db.query(DocumentChunk)
            .filter(
                DocumentChunk.document_id == document_id
            )
            .order_by(
                DocumentChunk.chunk_index
            )
            .all()
        )

    # =========================================================
    # DELETE CHUNKS BY DOCUMENT ID
    # =========================================================

    def delete_by_document_id(
        self,
        db: Session,
        document_id: int
    ) -> list[int]:

        # Get existing chunks first
        chunks = (
            db.query(DocumentChunk)
            .filter(
                DocumentChunk.document_id == document_id
            )
            .all()
        )

        # Store IDs before deleting
        chunk_ids = [
            chunk.id
            for chunk in chunks
        ]

        # Delete ORM objects individually
        # so SQLAlchemy session remains consistent
        for chunk in chunks:

            db.delete(chunk)

        db.commit()

        return chunk_ids

