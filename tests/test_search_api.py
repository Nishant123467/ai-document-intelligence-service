from fastapi.testclient import TestClient

from app.main import app
from app.api.search import service


client = TestClient(app)


def test_search_documents():
    original_ask_question = service.ask_question

    def fake_ask_question(db, question, top_k):
        return {
            "question": question,
            "answer": "The patient's blood pressure is 150/95.",
            "sources": [
                {
    "document_id": 1,
    "document_title": "Patient Report",
    "chunk_id": 10,
    "score": 0.92,
    "reason": "The document contains the patient's blood pressure measurement.",
}
            ],
        }

    service.ask_question = fake_ask_question

    try:
        response = client.post(
            "/documents/search",
            json={
                "query": "What is the patient blood pressure?",
                "top_k": 5,
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["question"] == (
            "What is the patient blood pressure?"
        )

        assert data["answer"] == (
            "The patient's blood pressure is 150/95."
        )

        assert len(data["sources"]) == 1

        assert data["sources"][0]["document_id"] == 1
        assert data["sources"][0]["document_title"] == "Patient Report"
        assert data["sources"][0]["chunk_id"] == 10
        assert data["sources"][0]["score"] == 0.92

    finally:
        service.ask_question = original_ask_question


def test_search_documents_default_top_k():
    original_ask_question = service.ask_question

    captured = {}

    def fake_ask_question(db, question, top_k):
        captured["question"] = question
        captured["top_k"] = top_k

        return {
            "question": question,
            "answer": "Test answer",
            "sources": [],
        }

    service.ask_question = fake_ask_question

    try:
        response = client.post(
            "/documents/search",
            json={
                "query": "What is diabetes?"
            },
        )

        assert response.status_code == 200

        assert captured["question"] == "What is diabetes?"
        assert captured["top_k"] == 5

    finally:
        service.ask_question = original_ask_question


def test_search_documents_rejects_invalid_top_k():
    response = client.post(
        "/documents/search",
        json={
            "query": "What is diabetes?",
            "top_k": 10,
        },
    )

    assert response.status_code == 422


def test_search_documents_requires_query():
    response = client.post(
        "/documents/search",
        json={
            "top_k": 5,
        },
    )

    assert response.status_code == 422