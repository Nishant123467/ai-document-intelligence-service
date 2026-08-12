from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.repositories.document_chunk_repository import (
    DocumentChunkRepository
)


def create_document(db_session):

    document = Document(
        title="Patient Clinical Report",
        category="Clinical",
        content="Patient has diabetes and hypertension."
    )

    db_session.add(document)
    db_session.commit()
    db_session.refresh(document)

    return document


def test_create_chunk(db_session):

    repository = DocumentChunkRepository()

    document = create_document(db_session)

    chunk = DocumentChunk(
        document_id=document.id,
        chunk_index=0,
        content="Patient has Type 2 diabetes."
    )

    result = repository.create(
        db_session,
        chunk
    )

    assert result.id is not None
    assert result.document_id == document.id
    assert result.chunk_index == 0
    assert result.content == "Patient has Type 2 diabetes."


def test_get_chunk_by_id(db_session):

    repository = DocumentChunkRepository()

    document = create_document(db_session)

    chunk = DocumentChunk(
        document_id=document.id,
        chunk_index=0,
        content="Blood pressure is 150/95."
    )

    created = repository.create(
        db_session,
        chunk
    )

    result = repository.get_by_id(
        db_session,
        created.id
    )

    assert result is not None
    assert result.id == created.id
    assert result.content == "Blood pressure is 150/95."


def test_get_chunks_by_document_id(db_session):

    repository = DocumentChunkRepository()

    document = create_document(db_session)

    chunk1 = DocumentChunk(
        document_id=document.id,
        chunk_index=0,
        content="First chunk."
    )

    chunk2 = DocumentChunk(
        document_id=document.id,
        chunk_index=1,
        content="Second chunk."
    )

    repository.create(
        db_session,
        chunk1
    )

    repository.create(
        db_session,
        chunk2
    )

    results = repository.get_by_document_id(
        db_session,
        document.id
    )

    assert len(results) == 2

    assert results[0].chunk_index == 0
    assert results[1].chunk_index == 1


def test_delete_chunks_by_document_id(db_session):

    repository = DocumentChunkRepository()

    document = create_document(db_session)

    chunk1 = DocumentChunk(
        document_id=document.id,
        chunk_index=0,
        content="First chunk."
    )

    chunk2 = DocumentChunk(
        document_id=document.id,
        chunk_index=1,
        content="Second chunk."
    )

    created1 = repository.create(
        db_session,
        chunk1
    )

    created2 = repository.create(
        db_session,
        chunk2
    )

    deleted_ids = repository.delete_by_document_id(
        db_session,
        document.id
    )

    assert set(deleted_ids) == {
        created1.id,
        created2.id
    }

    remaining = repository.get_by_document_id(
        db_session,
        document.id
    )

    assert remaining == []