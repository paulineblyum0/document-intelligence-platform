import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Document, DocumentChunk
from app.repositories import document as document_repository
from app.repositories import chunk as chunk_repository
from app.schemas.document import DocumentCreate, DocumentUpdate
from app.storage.local import LocalStorage


class DocumentNotFoundError(Exception):
    def __init__(self, document_id: uuid.UUID):
        super().__init__(f"Document {document_id} not found")
        self.document_id = document_id

class FileTooLargeError(Exception):
    def __init__(self, max_bytes: int):
        super().__init__(f"File exceeds the maximum size of {max_bytes} bytes")
        self.max_bytes = max_bytes


class UnsupportedFileTypeError(Exception):
    def __init__(self):
        super().__init__("Only PDF files are supported")


def create_document(db: Session, data: DocumentCreate) -> Document:
    try:
        document = document_repository.create_document(db, data)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return document

PDF_SIGNATURE = b"%PDF-"


def upload_document(
    db: Session,
    storage: LocalStorage,
    filename: str | None,
    data: bytes,
) -> Document:
    if len(data) > settings.max_upload_bytes:
        raise FileTooLargeError(settings.max_upload_bytes)
    if not data.startswith(PDF_SIGNATURE):
        raise UnsupportedFileTypeError()

    safe_filename = Path(filename or "").name[:255] or "upload.pdf"
    metadata = DocumentCreate(
        filename=safe_filename,
        content_type="application/pdf",
        size_bytes=len(data),
    )

    document_id = None
    try:
        document = document_repository.create_document(db, metadata)
        document_id = document.id
        storage.save(document_id, data)
        db.commit()
    except Exception:
        db.rollback()
        if document_id is not None:
            storage.delete(document_id)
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

def delete_document(db: Session, storage: LocalStorage, document_id: uuid.UUID) -> None:
    document = get_document(db, document_id)
    try:
        document_repository.delete_document(db, document)
        db.commit()
    except Exception:
        db.rollback()
        raise
    storage.delete(document_id)

def list_chunks(db: Session, document_id: uuid.UUID) -> list[DocumentChunk]:
    get_document(db, document_id)
    return chunk_repository.list_chunks(db, document_id)