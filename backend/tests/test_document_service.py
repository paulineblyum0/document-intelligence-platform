import pytest
from sqlalchemy.exc import IntegrityError

from app.schemas.document import DocumentCreate
from app.services import document as document_service


def test_create_rolls_back_when_database_rejects_row(db):
    bad_data = DocumentCreate.model_construct(
        filename="bad.pdf",
        content_type="application/pdf",
        size_bytes=-1,
    )

    with pytest.raises(IntegrityError):
        document_service.create_document(db, bad_data)

    assert document_service.list_documents(db) == []