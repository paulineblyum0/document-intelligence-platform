import uuid

from fastapi.testclient import TestClient

from app.db.models import Document, DocumentChunk, DocumentStatus
from app.db.session import SessionLocal
from app.main import app
from app.services import document as document_service
from app.services import processing as processing_service

CORRUPT_PDF = b"%PDF-1.4\nnot really a pdf\n"


def upload(client, data, filename="paper.pdf"):
    return client.post(
        "/documents/upload",
        files={"file": (filename, data, "application/pdf")},
    )


def get_chunks(client, document_id):
    return client.get(f"/documents/{document_id}/chunks").json()


def test_upload_processes_pdf_into_chunks(client, make_pdf):
    data = make_pdf(["Introduction to retrieval", "Results and discussion"])

    body = upload(client, data).json()

    assert body["status"] == "completed"
    assert body["error_message"] is None
    chunks = get_chunks(client, body["id"])
    assert [chunk["page_number"] for chunk in chunks] == [1, 2]
    assert [chunk["chunk_index"] for chunk in chunks] == [0, 1]
    assert "Introduction to retrieval" in chunks[0]["content"]


def test_long_page_is_split_into_several_chunks(client, make_pdf):
    data = make_pdf(["retrieval " * 150])

    body = upload(client, data).json()

    chunks = get_chunks(client, body["id"])
    assert len(chunks) > 1
    assert all(chunk["page_number"] == 1 for chunk in chunks)


def test_pdf_without_text_is_marked_failed(client, make_pdf):
    body = upload(client, make_pdf(["", ""])).json()

    assert body["status"] == "failed"
    assert "scanned" in body["error_message"]
    assert get_chunks(client, body["id"]) == []


def test_corrupt_pdf_is_marked_failed(client):
    response = upload(client, CORRUPT_PDF)

    assert response.status_code == 201
    assert response.json()["status"] == "failed"


def test_reprocessing_replaces_chunks_instead_of_duplicating(client, make_pdf):
    body = upload(client, make_pdf(["Some text", "More text"])).json()
    first_chunks = get_chunks(client, body["id"])

    response = client.post(f"/documents/{body['id']}/process")

    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    assert len(get_chunks(client, body["id"])) == len(first_chunks)


def test_missing_file_is_marked_failed(client, make_pdf, storage):
    body = upload(client, make_pdf(["Some text"])).json()
    storage.delete(uuid.UUID(body["id"]))

    response = client.post(f"/documents/{body['id']}/process")

    assert response.json()["status"] == "failed"
    assert response.json()["error_message"] == "The original file is missing"


def test_unexpected_error_is_marked_failed_with_generic_message(
    client, make_pdf, storage, monkeypatch
):
    body = upload(client, make_pdf(["Some text"])).json()

    def broken_read(document_id):
        raise RuntimeError("secret internal details")

    monkeypatch.setattr(storage, "read", broken_read)

    response = client.post(f"/documents/{body['id']}/process")

    assert response.json()["status"] == "failed"
    assert "secret" not in response.json()["error_message"]


def test_deleting_document_deletes_its_chunks(client, make_pdf, db):
    body = upload(client, make_pdf(["Some text"])).json()

    client.delete(f"/documents/{body['id']}")

    assert db.query(DocumentChunk).count() == 0


def test_chunks_for_missing_document_returns_404(client):
    response = client.get(f"/documents/{uuid.uuid4()}/chunks")

    assert response.status_code == 404


def test_process_missing_document_returns_404(client):
    response = client.post(f"/documents/{uuid.uuid4()}/process")

    assert response.status_code == 404

def test_failed_reprocessing_removes_old_chunks(client, make_pdf, storage):
    body = upload(client, make_pdf(["Some text"])).json()
    assert len(get_chunks(client, body["id"])) == 1
    storage.delete(uuid.UUID(body["id"]))

    response = client.post(f"/documents/{body['id']}/process")

    assert response.json()["status"] == "failed"
    assert get_chunks(client, body["id"]) == []


def test_document_deleted_during_processing_returns_404(
    client, make_pdf, storage, monkeypatch
):
    body = upload(client, make_pdf(["Some text"])).json()
    document_id = uuid.UUID(body["id"])
    real_extract_pages = processing_service.extract_pages

    def delete_then_extract(data):
        with SessionLocal() as other_session:
            document_service.delete_document(other_session, storage, document_id)
        return real_extract_pages(data)

    monkeypatch.setattr(processing_service, "extract_pages", delete_then_extract)

    response = client.post(f"/documents/{document_id}/process")

    assert response.status_code == 404


def test_startup_recovers_interrupted_documents(client, make_pdf, db):
    body = upload(client, make_pdf(["Some text"])).json()
    document = db.get(Document, uuid.UUID(body["id"]))
    document.status = DocumentStatus.PROCESSING
    db.commit()

    with TestClient(app) as restarted_client:
        response = restarted_client.get(f"/documents/{body['id']}")

    assert response.json()["status"] == "failed"


def test_interrupted_documents_are_marked_failed(client, make_pdf, db):
    interrupted = upload(client, make_pdf(["Some text"])).json()
    finished = upload(client, make_pdf(["Other text"])).json()
    document = db.get(Document, uuid.UUID(interrupted["id"]))
    document.status = DocumentStatus.PROCESSING
    db.commit()

    processing_service.fail_interrupted_documents(db)

    body = client.get(f"/documents/{interrupted['id']}").json()
    assert body["status"] == "failed"
    assert "interrupted" in body["error_message"]
    assert get_chunks(client, interrupted["id"]) == []
    assert client.get(f"/documents/{finished['id']}").json()["status"] == "completed"