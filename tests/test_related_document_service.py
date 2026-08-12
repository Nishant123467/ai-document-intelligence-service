from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from app.services.related_document_service import RelatedDocumentService


def test_get_related_documents_raises_when_document_not_found(
    db_session
):
    service = RelatedDocumentService()

    service.document_repository = Mock()

    service.document_repository.get_by_id.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        service.get_related_documents(
            db=db_session,
            document_id=999,
            top_k=5
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Document not found"

def test_get_related_documents_returns_empty_when_no_chunks(
    db_session
):
    service = RelatedDocumentService()

    # Mock repositories and services
    service.document_repository = Mock()
    service.chunk_repository = Mock()

    # Document exists
    document = Mock()
    document.id = 1
    document.title = "Diabetes Report"

    service.document_repository.get_by_id.return_value = document

    # Document has no chunks
    service.chunk_repository.get_by_document_id.return_value = []

    result = service.get_related_documents(
        db=db_session,
        document_id=1,
        top_k=5
    )

    assert result == {
        "document_id": 1,
        "related_documents": []
    }



def test_get_related_documents_excludes_same_document_chunks(
    db_session
):
    service = RelatedDocumentService()

    # Mock dependencies
    service.document_repository = Mock()
    service.chunk_repository = Mock()
    service.embedding_service = Mock()
    service.vector_store = Mock()
    service.llm_service = Mock()

    # Requested document
    document = Mock()
    document.id = 1
    document.title = "Diabetes Report"

    service.document_repository.get_by_id.return_value = document

    # Chunk belonging to requested document
    source_chunk = Mock()
    source_chunk.id = 10
    source_chunk.document_id = 1
    source_chunk.content = "Patient has diabetes."

    service.chunk_repository.get_by_document_id.return_value = [
        source_chunk
    ]

    # Generate embedding for source chunk
    service.embedding_service.generate_embedding.return_value = [
        0.1,
        0.2,
        0.3
    ]

    # FAISS returns a chunk from the SAME document
    service.vector_store.search.return_value = [
        {
            "chunk_id": 10,
            "score": 0.95
        }
    ]

    # Return the same chunk when requested
    service.chunk_repository.get_by_id.return_value = source_chunk

    result = service.get_related_documents(
        db=db_session,
        document_id=1,
        top_k=5
    )

    assert result == {
        "document_id": 1,
        "related_documents": []
    }



def test_get_related_documents_returns_similar_document(
    db_session
):
    service = RelatedDocumentService()

    # Mock dependencies
    service.document_repository = Mock()
    service.chunk_repository = Mock()
    service.embedding_service = Mock()
    service.vector_store = Mock()
    service.llm_service = Mock()

    # -------------------------------------------------
    # Requested document
    # -------------------------------------------------

    source_document = Mock()
    source_document.id = 1
    source_document.title = "Diabetes Report"

    service.document_repository.get_by_id.side_effect = (
        lambda db, document_id: {
            1: source_document,
            2: related_document
        }.get(document_id)
    )

    # -------------------------------------------------
    # Source chunk
    # -------------------------------------------------

    source_chunk = Mock()
    source_chunk.id = 10
    source_chunk.document_id = 1
    source_chunk.content = "Patient has Type 2 diabetes."

    service.chunk_repository.get_by_document_id.return_value = [
        source_chunk
    ]

    # -------------------------------------------------
    # Related document
    # -------------------------------------------------

    related_document = Mock()
    related_document.id = 2
    related_document.title = "Hypertension and Diabetes Report"

    related_chunk = Mock()
    related_chunk.id = 20
    related_chunk.document_id = 2
    related_chunk.content = (
        "Patient has diabetes and hypertension."
    )

    service.chunk_repository.get_by_id.return_value = (
        related_chunk
    )

    # -------------------------------------------------
    # Embedding
    # -------------------------------------------------

    service.embedding_service.generate_embedding.return_value = [
        0.1,
        0.2,
        0.3
    ]

    # -------------------------------------------------
    # FAISS similarity result
    # -------------------------------------------------

    service.vector_store.search.return_value = [
        {
            "chunk_id": 20,
            "score": 0.92
        }
    ]

    # -------------------------------------------------
    # LLM recommendation reason
    # -------------------------------------------------

    service.llm_service.generate_relevance_reason.return_value = (
        "Both documents discuss diabetes and related conditions."
    )

    # -------------------------------------------------
    # Execute
    # -------------------------------------------------

    result = service.get_related_documents(
        db=db_session,
        document_id=1,
        top_k=5
    )

    # -------------------------------------------------
    # Assertions
    # -------------------------------------------------

    assert result["document_id"] == 1

    assert len(
        result["related_documents"]
    ) == 1

    related = result["related_documents"][0]

    assert related["document_id"] == 2
    assert related["title"] == "Hypertension and Diabetes Report"
    assert related["score"] == 0.92
    assert (
        related["reason"]
        == "Both documents discuss diabetes and related conditions."
    )