
import pytest
from fastapi import HTTPException

from app.services.document_service import DocumentService
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.document_status import DocumentStatus


class FakeRepository:

    def __init__(self):
        self.documents = {}
        self.next_id = 1

    def create(self, db, document):

        document.id = self.next_id
        self.next_id += 1

        self.documents[document.id] = document

        return document

    def get_by_id(self, db, document_id):

        return self.documents.get(document_id)

    def get_all(self, db, skip=0, limit=20):

        documents = list(self.documents.values())

        return documents[skip:skip + limit]

    def update(self, db, document):

        self.documents[document.id] = document

        return document

    def delete(self, db, document):

        self.documents.pop(document.id, None)

    def get_by_content_hash(
    self,
    db,
    content_hash
    ):
     
     for document in self.documents:

        if document.content_hash == content_hash:
            return document

     return None


class FakeChunkRepository:

    def __init__(self):

        self.chunks = []
        self.next_id = 1

    def create(self, db, chunk):

        chunk.id = self.next_id
        self.next_id += 1

        self.chunks.append(chunk)

        return chunk

    def get_by_id(self, db, chunk_id):

        for chunk in self.chunks:

            if chunk.id == chunk_id:
                return chunk

        return None

    def get_by_document_id(self, db, document_id):

        return [
            chunk
            for chunk in self.chunks
            if chunk.document_id == document_id
        ]

    def delete_by_document_id(self, db, document_id):

        deleted_ids = [
            chunk.id
            for chunk in self.chunks
            if chunk.document_id == document_id
        ]

        self.chunks = [
            chunk
            for chunk in self.chunks
            if chunk.document_id != document_id
        ]

        return deleted_ids


class FakeChunkingService:

    def split_text(self, text):

        return [
            "Patient has diabetes.",
            "Patient has hypertension.",
            "Blood pressure is 150/95."
        ]


class FakeVectorService:

    def __init__(self):

        self.added_chunks = []
        self.deleted_chunks = []

    def add_chunk(self, chunk_id, content):

        self.added_chunks.append(
            {
                "chunk_id": chunk_id,
                "content": content
            }
        )

    def delete_chunk(self, chunk_id):

        self.deleted_chunks.append(chunk_id)


class FakeLLMService:

    def generate_summary(self, content):

        return "Patient has diabetes and hypertension."

    def generate_category(self, content):

        return "Clinical"


@pytest.fixture
def service():

    service = DocumentService.__new__(
        DocumentService
    )

    service.repository = FakeRepository()
    service.chunk_repository = FakeChunkRepository()
    service.chunking_service = FakeChunkingService()
    service.vector_service = FakeVectorService()
    service.llm_service = FakeLLMService()

    return service


@pytest.fixture
def document_data():

    from app.schemas.document import DocumentCreate

    return DocumentCreate(
        title="Patient Report",
        category=None,
        description="Clinical patient report",
        content=(
            "Patient has diabetes. "
            "Patient has hypertension. "
            "Blood pressure is 150/95."
        )
    )


def test_create_document_processes_document(
    service,
    document_data
):

    document = service.create_document(
        db=None,
        data=document_data
    )

    assert document.id == 1

    assert document.status == (
        DocumentStatus.PROCESSED.value
    )

    assert document.summary == (
        "Patient has diabetes and hypertension."
    )

    assert document.category == "Clinical"


def test_create_document_creates_chunks(
    service,
    document_data
):

    document = service.create_document(
        db=None,
        data=document_data
    )

    chunks = (
        service.chunk_repository
        .get_by_document_id(
            None,
            document.id
        )
    )

    assert len(chunks) == 3

    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1
    assert chunks[2].chunk_index == 2


def test_create_document_adds_vectors(
    service,
    document_data
):

    document = service.create_document(
        db=None,
        data=document_data
    )

    assert len(
        service.vector_service.added_chunks
    ) == 3


def test_get_document_returns_document(
    service,
    document_data
):

    created = service.create_document(
        db=None,
        data=document_data
    )

    result = service.get_document(
        db=None,
        document_id=created.id
    )

    assert result.id == created.id
    assert result.title == "Patient Report"


def test_get_document_raises_when_not_found(
    service
):

    with pytest.raises(HTTPException) as exc:

        service.get_document(
            db=None,
            document_id=999
        )

    assert exc.value.status_code == 404
    assert exc.value.detail == "Document not found"


def test_list_documents_validates_page(
    service
):

    with pytest.raises(HTTPException) as exc:

        service.list_documents(
            db=None,
            page=0,
            limit=20
        )

    assert exc.value.status_code == 400


def test_list_documents_validates_limit(
    service
):

    with pytest.raises(HTTPException) as exc:

        service.list_documents(
            db=None,
            page=1,
            limit=101
        )

    assert exc.value.status_code == 400


def test_delete_document_removes_document_and_vectors(
    service,
    document_data
):

    document = service.create_document(
        db=None,
        data=document_data
    )

    chunks = (
        service.chunk_repository
        .get_by_document_id(
            None,
            document.id
        )
    )

    chunk_ids = [
        chunk.id
        for chunk in chunks
    ]

    service.delete_document(
        db=None,
        document_id=document.id
    )

    assert service.repository.get_by_id(
        None,
        document.id
    ) is None

    assert (
        service.vector_service.deleted_chunks
        == chunk_ids
    )


def test_update_document_without_content_change(
    service,
    document_data
):

    document = service.create_document(
        db=None,
        data=document_data
    )

    from app.schemas.document import DocumentUpdate

    update_data = DocumentUpdate(
        title="Updated Patient Report"
    )

    updated = service.update_document(
        db=None,
        document_id=document.id,
        data=update_data
    )

    assert updated.title == "Updated Patient Report"

    assert updated.status == (
        DocumentStatus.PROCESSED.value
    )

