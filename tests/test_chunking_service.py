from app.services.chunking_service import ChunkingService


def test_text_is_split_into_chunks():
    text = """
    Patient Clinical Report.

    Patient has Type 2 diabetes.

    The patient also has hypertension.

    Blood pressure is 150/95.

    Blood glucose level is elevated.

    The patient should continue regular monitoring.
    """

    chunker = ChunkingService(
        chunk_size=100,
        chunk_overlap=20
    )

    chunks = chunker.split_text(text)

    assert len(chunks) > 1
    assert all(isinstance(chunk, str) for chunk in chunks)
    assert all(chunk.strip() for chunk in chunks)


def test_chunking_preserves_content():
    text = (
        "Patient has Type 2 diabetes. "
        "The patient also has hypertension. "
        "Blood pressure is 150/95."
    )

    chunker = ChunkingService(
        chunk_size=100,
        chunk_overlap=20
    )

    chunks = chunker.split_text(text)

    combined_text = " ".join(chunks)

    assert "Type 2 diabetes" in combined_text
    assert "hypertension" in combined_text
    assert "150/95" in combined_text