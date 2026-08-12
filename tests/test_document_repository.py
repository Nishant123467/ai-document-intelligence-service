from app.models.document import Document
from app.repositories.document_repository import DocumentRepository


def create_document():

    return Document(
        title="Patient Clinical Report",
        category="Clinical",
        description="Patient medical information",
        summary="Patient has diabetes and hypertension.",
        content=(
            "Patient has Type 2 diabetes. "
            "Blood pressure is 150/95."
        )
    )


def test_create_document(db_session):

    repository = DocumentRepository()

    document = create_document()

    result = repository.create(
        db_session,
        document
    )

    assert result.id is not None
    assert result.title == "Patient Clinical Report"
    assert result.category == "Clinical"


def test_get_document_by_id(db_session):

    repository = DocumentRepository()

    document = create_document()

    created = repository.create(
        db_session,
        document
    )

    result = repository.get_by_id(
        db_session,
        created.id
    )

    assert result is not None
    assert result.id == created.id
    assert result.title == "Patient Clinical Report"


def test_get_non_existing_document(db_session):

    repository = DocumentRepository()

    result = repository.get_by_id(
        db_session,
        999999
    )

    assert result is None


def test_get_all_documents(db_session):

    repository = DocumentRepository()

    document1 = create_document()

    document2 = Document(
        title="Second Patient Report",
        category="Clinical",
        content="Patient has hypertension."
    )

    repository.create(
        db_session,
        document1
    )

    repository.create(
        db_session,
        document2
    )

    results = repository.get_all(
        db_session,
        skip=0,
        limit=20
    )

    assert len(results) == 2


def test_update_document(db_session):

    repository = DocumentRepository()

    document = create_document()

    created = repository.create(
        db_session,
        document
    )

    created.title = "Updated Patient Report"
    created.category = "Updated Clinical"

    result = repository.update(
        db_session,
        created
    )

    assert result.title == "Updated Patient Report"
    assert result.category == "Updated Clinical"


def test_delete_document(db_session):

    repository = DocumentRepository()

    document = create_document()

    created = repository.create(
        db_session,
        document
    )

    document_id = created.id

    repository.delete(
        db_session,
        created
    )

    result = repository.get_by_id(
        db_session,
        document_id
    )

    assert result is None