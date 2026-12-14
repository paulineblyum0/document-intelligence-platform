import uuid

import pytest

from app.core.config import settings
from app.db.models import Document
from app.services import document as document_service

FAKE_PDF = b"%PDF-1.4\n% minimal test file\n%%EOF\n"


def upload(client, data=FAKE_PDF, filename="paper.pdf"):
    return client.post(
        "/documents/upload",
        files={"file": (filename, data, "application/pdf")},
    )


def test_upload_pdf_creates_document_and_stores_file(client, storage):
    response = upload(client)

    assert response.status_code == 201
    body = response.json()
    assert body["filename"] == "paper.pdf"
    assert body["content_type"] == "application/pdf"
    assert body["size_bytes"] == len(FAKE_PDF)
    assert body["status"] == "pending"
    assert storage.read(uuid.UUID(body["id"])) == FAKE_PDF


def test_upload_rejects_non_pdf(client, db):
    response = upload(client, data=b"just some text", filename="notes.pdf")

    assert response.status_code == 415
    assert db.query(Document).count() == 0


def test_upload_rejects_empty_file(client):
    response = upload(client, data=b"")

    assert response.status_code == 415


def test_upload_rejects_file_over_size_limit(client, monkeypatch):
    monkeypatch.setattr(settings, "max_upload_bytes", 10)

    response = upload(client)

    assert response.status_code == 413


def test_upload_strips_directories_from_filename(client):
    response = upload(client, filename="../../secret/evil.pdf")

    assert response.status_code == 201
    assert response.json()["filename"] == "evil.pdf"


def test_upload_ignores_client_content_type(client):
    response = client.post(
        "/documents/upload",
        files={"file": ("paper.pdf", FAKE_PDF, "image/png")},
    )

    assert response.status_code == 201
    assert response.json()["content_type"] == "application/pdf"


def test_delete_removes_stored_file(client, storage):
    document_id = upload(client).json()["id"]

    response = client.delete(f"/documents/{document_id}")

    assert response.status_code == 204
    assert not storage.exists(uuid.UUID(document_id))


class FailingStorage:
    def __init__(self):
        self.deleted = []

    def save(self, document_id, data):
        raise OSError("disk full")

    def delete(self, document_id):
        self.deleted.append(document_id)


def test_upload_rolls_back_record_when_file_save_fails(db):
    storage = FailingStorage()

    with pytest.raises(OSError):
        document_service.upload_document(db, storage, "paper.pdf", FAKE_PDF)

    assert db.query(Document).count() == 0
    assert len(storage.deleted) == 1