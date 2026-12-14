import uuid

from sqlalchemy.orm import Session

from app.db.models import Document
from app.repositories import document as document_repository
from app.schemas.document import DocumentCreate, DocumentUpdate


class DocumentNotFoundError(Exception):
    def __init__(self, document_id: uuid.UUID):
        super().__init__(f"Document {document_id} not found")
        self.document_id = document_id


def create_document(db: Session, data: DocumentCreate) -> Document:
    try:
        document = document_repository.create_document(db, data)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return document


def get_document(db: Session, document_id: uuid.UUID) -> Document:
    document = document_repository.get_document(db, document_id)
    if document is None:
        raise DocumentNotFoundError(document_id)
    return document


def list_documents(db: Session, limit: int = 50, offset: int = 0) -> list[Document]:
    return document_repository.list_documents(db, limit=limit, offset=offset)


def update_document(db: Session, document_id: uuid.UUID, data: DocumentUpdate) -> Document:
    document = get_document(db, document_id)
    try:
        document = document_repository.update_document(db, document, data)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return document


def delete_document(db: Session, document_id: uuid.UUID) -> None:
    document = get_document(db, document_id)
    try:
        document_repository.delete_document(db, document)
        db.commit()
    except Exception:
        db.rollback()
        raise