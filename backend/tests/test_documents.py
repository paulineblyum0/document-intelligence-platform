import uuid

FAKE_PDF = b"%PDF-1.4\n% minimal test file\n%%EOF\n"


def create_document(client, filename="paper.pdf"):
    response = client.post(
        "/documents/upload",
        files={"file": (filename, FAKE_PDF, "application/pdf")},
    )
    assert response.status_code == 201
    return response.json()


# --- list ---


def test_list_documents_is_empty_at_start(client):
    response = client.get("/documents")

    assert response.status_code == 200
    assert response.json() == []


def test_list_documents_returns_newest_first(client):
    create_document(client, filename="first.pdf")
    create_document(client, filename="second.pdf")

    response = client.get("/documents")

    names = [doc["filename"] for doc in response.json()]
    assert names == ["second.pdf", "first.pdf"]


def test_list_documents_respects_limit(client):
    for i in range(3):
        create_document(client, filename=f"doc{i}.pdf")

    response = client.get("/documents?limit=2")

    assert len(response.json()) == 2


def test_list_documents_rejects_limit_over_100(client):
    response = client.get("/documents?limit=500")

    assert response.status_code == 422


# --- get ---


def test_get_document_returns_it(client):
    created = create_document(client)

    response = client.get(f"/documents/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_document_returns_404(client):
    response = client.get(f"/documents/{uuid.uuid4()}")

    assert response.status_code == 404


def test_get_document_with_invalid_id_returns_422(client):
    response = client.get("/documents/banana")

    assert response.status_code == 422


# --- update ---


def test_update_document_changes_filename_only(client):
    created = create_document(client)

    response = client.patch(f"/documents/{created['id']}", json={"filename": "renamed.pdf"})

    assert response.status_code == 200
    body = response.json()
    assert body["filename"] == "renamed.pdf"
    assert body["size_bytes"] == created["size_bytes"]
    assert body["created_at"] == created["created_at"]
    assert body["updated_at"] > created["updated_at"]


def test_update_missing_document_returns_404(client):
    response = client.patch(f"/documents/{uuid.uuid4()}", json={"filename": "x.pdf"})

    assert response.status_code == 404


def test_update_document_rejects_unknown_fields(client):
    created = create_document(client)

    response = client.patch(f"/documents/{created['id']}", json={"file_name": "renamed.pdf"})

    assert response.status_code == 422


def test_update_document_rejects_null_filename(client):
    created = create_document(client)

    response = client.patch(f"/documents/{created['id']}", json={"filename": None})

    assert response.status_code == 422


# --- delete ---


def test_delete_document_returns_204_then_404(client):
    created = create_document(client)

    delete_response = client.delete(f"/documents/{created['id']}")
    get_response = client.get(f"/documents/{created['id']}")

    assert delete_response.status_code == 204
    assert get_response.status_code == 404


def test_delete_missing_document_returns_404(client):
    response = client.delete(f"/documents/{uuid.uuid4()}")

    assert response.status_code == 404
