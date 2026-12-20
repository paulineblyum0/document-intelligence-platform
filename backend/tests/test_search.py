import uuid


def upload(client, make_pdf, pages, filename="paper.pdf"):
    response = client.post(
        "/documents/upload",
        files={"file": (filename, make_pdf(pages), "application/pdf")},
    )
    assert response.json()["status"] == "completed"
    return response.json()


def search(client, q, **params):
    response = client.get("/search", params={"q": q, **params})
    assert response.status_code == 200
    return response.json()


def test_finds_chunk_with_document_and_page(client, make_pdf):
    document = upload(client, make_pdf, ["Cats sleep a lot.", "Neural retrieval methods."])

    results = search(client, "retrieval")

    assert len(results) == 1
    assert results[0]["document_id"] == document["id"]
    assert results[0]["filename"] == "paper.pdf"
    assert results[0]["page_number"] == 2
    assert "Neural retrieval" in results[0]["content"]
    assert results[0]["score"] > 0


def test_matches_other_forms_of_a_word(client, make_pdf):
    upload(client, make_pdf, ["We evaluate the retrieval system."])

    assert len(search(client, "retrieving")) == 1


def test_requires_every_word_to_match(client, make_pdf):
    upload(client, make_pdf, ["Retrieval with dense embeddings.", "Retrieval with keywords."])

    results = search(client, "retrieval embeddings")

    assert [result["page_number"] for result in results] == [1]


def test_ranks_more_relevant_chunks_first(client, make_pdf):
    upload(
        client,
        make_pdf,
        ["Retrieval is mentioned once here.", "Retrieval, retrieval and more retrieval."],
    )

    results = search(client, "retrieval")

    assert [result["page_number"] for result in results] == [2, 1]
    assert results[0]["score"] > results[1]["score"]


def test_filters_by_document(client, make_pdf):
    upload(client, make_pdf, ["Retrieval in the first paper."], filename="first.pdf")
    second = upload(client, make_pdf, ["Retrieval in the second paper."], filename="second.pdf")

    results = search(client, "retrieval", document_id=second["id"])

    assert [result["filename"] for result in results] == ["second.pdf"]


def test_respects_limit(client, make_pdf):
    upload(client, make_pdf, [f"Retrieval note {i}." for i in range(5)])

    assert len(search(client, "retrieval", limit=3)) == 3


def test_no_match_returns_empty_list(client, make_pdf):
    upload(client, make_pdf, ["Retrieval methods."])

    assert search(client, "photosynthesis") == []


def test_query_of_only_stop_words_returns_empty_list(client, make_pdf):
    upload(client, make_pdf, ["The theory of everything."])

    assert search(client, "the of") == []


def test_query_is_treated_as_text_not_sql(client, make_pdf):
    upload(client, make_pdf, ["Retrieval methods."])

    assert search(client, "'); DROP TABLE documents; --") == []
    assert len(client.get("/documents").json()) == 1


def test_empty_query_is_rejected(client):
    assert client.get("/search", params={"q": ""}).status_code == 422


def test_limit_over_50_is_rejected(client):
    assert client.get("/search", params={"q": "retrieval", "limit": 51}).status_code == 422


def test_unknown_document_returns_empty_list(client, make_pdf):
    upload(client, make_pdf, ["Retrieval methods."])

    assert search(client, "retrieval", document_id=str(uuid.uuid4())) == []
