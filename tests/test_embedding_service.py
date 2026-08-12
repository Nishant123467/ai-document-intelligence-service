import pytest

from app.services.embedding_service import EmbeddingService


@pytest.fixture(scope="session")
def embedding_service():

    return EmbeddingService()


def test_embedding_is_generated(embedding_service):

    text = "Patient has Type 2 diabetes."

    embedding = embedding_service.generate_embedding(text)

    assert embedding is not None
    assert len(embedding) > 0


def test_embedding_has_consistent_dimension(embedding_service):

    embedding1 = embedding_service.generate_embedding(
        "Patient has diabetes."
    )

    embedding2 = embedding_service.generate_embedding(
        "Patient has hypertension."
    )

    assert len(embedding1) == len(embedding2)