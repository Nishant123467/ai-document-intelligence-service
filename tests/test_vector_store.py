from app.services.vector_store import VectorStore


def test_empty_vector_store_returns_no_results(tmp_path):

    index_path = tmp_path / "test.index"
    ids_path = tmp_path / "chunk_ids.json"

    vector_store = VectorStore(
        dimension=3,
        index_path=str(index_path),
        ids_path=str(ids_path)
    )

    results = vector_store.search(
        [1.0, 0.0, 0.0],
        top_k=5
    )

    assert results == []


def test_add_and_search_vector(tmp_path):

    index_path = tmp_path / "test.index"
    ids_path = tmp_path / "chunk_ids.json"

    vector_store = VectorStore(
        dimension=3,
        index_path=str(index_path),
        ids_path=str(ids_path)
    )

    vector_store.add(
        embedding=[1.0, 0.0, 0.0],
        chunk_id=101
    )

    results = vector_store.search(
        embedding=[1.0, 0.0, 0.0],
        top_k=5
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == 101
    assert results[0]["score"] > 0.99


def test_search_returns_most_similar_vector(tmp_path):

    index_path = tmp_path / "test.index"
    ids_path = tmp_path / "chunk_ids.json"

    vector_store = VectorStore(
        dimension=3,
        index_path=str(index_path),
        ids_path=str(ids_path)
    )

    vector_store.add(
        embedding=[1.0, 0.0, 0.0],
        chunk_id=101
    )

    vector_store.add(
        embedding=[0.0, 1.0, 0.0],
        chunk_id=102
    )

    results = vector_store.search(
        embedding=[1.0, 0.0, 0.0],
        top_k=1
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == 101


def test_delete_vector(tmp_path):

    index_path = tmp_path / "test.index"
    ids_path = tmp_path / "chunk_ids.json"

    vector_store = VectorStore(
        dimension=3,
        index_path=str(index_path),
        ids_path=str(ids_path)
    )

    vector_store.add(
        embedding=[1.0, 0.0, 0.0],
        chunk_id=101
    )

    vector_store.add(
        embedding=[0.0, 1.0, 0.0],
        chunk_id=102
    )

    vector_store.delete(101)

    results = vector_store.search(
        embedding=[1.0, 0.0, 0.0],
        top_k=5
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == 102