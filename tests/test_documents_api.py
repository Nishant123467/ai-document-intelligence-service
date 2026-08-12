from fastapi.testclient import TestClient

from app.main import app
from app.api.documents import service


client = TestClient(app)


def test_create_document():
    original_create = service.create_document

    def fake_create_document(db, data):
        return {
            "id": 1,
            "title": data.title,
            "category": data.category,
            "description": data.description,
            "summary": "Test summary",
            "content": data.content,
            "uploaded_at": "2026-08-12T12:00:00",
            "status": "processed",
        }

    service.create_document = fake_create_document

    try:
        response = client.post(
            "/documents",
            json={
                "title": "Diabetes Report",
                "category": "Healthcare",
                "description": "Patient report",
                "content": "Patient has Type 2 diabetes.",
            },
        )

        assert response.status_code == 201

        data = response.json()

        assert data["id"] == 1
        assert data["title"] == "Diabetes Report"
        assert data["status"] == "processed"

    finally:
        service.create_document = original_create


def test_get_document():
    original_get = service.get_document

    def fake_get_document(db, document_id):
        return {
            "id": document_id,
            "title": "Diabetes Report",
            "category": "Healthcare",
            "description": "Patient report",
            "summary": "Test summary",
            "content": "Patient has diabetes.",
            "uploaded_at": "2026-08-12T12:00:00",
            "status": "processed",
        }

    service.get_document = fake_get_document

    try:
        response = client.get("/documents/1")

        assert response.status_code == 200

        data = response.json()

        assert data["id"] == 1
        assert data["title"] == "Diabetes Report"

    finally:
        service.get_document = original_get


def test_list_documents():
    original_list = service.list_documents

    def fake_list_documents(db, page, limit):
        return [
            {
                "id": 1,
                "title": "Diabetes Report",
                "category": "Healthcare",
                "description": "Patient report",
                "summary": "Test summary",
                "content": "Patient has diabetes.",
                "uploaded_at": "2026-08-12T12:00:00",
                "status": "processed",
            }
        ]

    service.list_documents = fake_list_documents

    try:
        response = client.get(
            "/documents",
            params={
                "page": 1,
                "limit": 20,
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 1
        assert data[0]["id"] == 1

    finally:
        service.list_documents = original_list


def test_update_document():
    original_update = service.update_document

    def fake_update_document(db, document_id, data):
        return {
            "id": document_id,
            "title": data.title or "Original Title",
            "category": data.category,
            "description": data.description,
            "summary": "Updated summary",
            "content": data.content or "Original content",
            "uploaded_at": "2026-08-12T12:00:00",
            "status": "processed",
        }

    service.update_document = fake_update_document

    try:
        response = client.put(
            "/documents/1",
            json={
                "title": "Updated Diabetes Report"
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["id"] == 1
        assert data["title"] == "Updated Diabetes Report"

    finally:
        service.update_document = original_update


def test_delete_document():
    original_delete = service.delete_document

    def fake_delete_document(db, document_id):
        return None

    service.delete_document = fake_delete_document

    try:
        response = client.delete("/documents/1")

        assert response.status_code == 204

    finally:
        service.delete_document = original_delete