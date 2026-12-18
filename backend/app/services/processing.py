import logging
import uuid

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Document, DocumentStatus
from app.ingestion.chunking import chunk_pages
from app.ingestion.pdf import PdfExtractionError, extract_pages
from app.repositories import chunk as chunk_repository
from app.repositories import document as document_repository
from app.services.document import get_document
from app.storage.local import LocalStorage

logger = logging.getLogger(__name__)


def process_document(db: Session, storage: LocalStorage, document_id: uuid.UUID) -> Document:
    document = get_document(db, document_id)
    _set_status(db, document, DocumentStatus.PROCESSING)

    try:
        pages = extract_pages(storage.read(document_id))
        chunks = chunk_pages(pages, settings.chunk_size, settings.chunk_overlap)
        chunk_repository.replace_chunks(db, document_id, chunks)
        document.status = DocumentStatus.COMPLETED
        db.commit()
    except PdfExtractionError as exc:
        return _mark_failed(db, document_id, str(exc))
    except FileNotFoundError:
        return _mark_failed(db, document_id, "The original file is missing")
    except Exception:
        logger.exception("Unexpected error while processing document %s", document_id)
        return _mark_failed(db, document_id, "Unexpected error while processing the document")

    return document


def fail_interrupted_documents(db: Session) -> None:
    for document_id in document_repository.list_ids_by_status(db, DocumentStatus.PROCESSING):
        _mark_failed(db, document_id, "Processing was interrupted; please try again")


def _mark_failed(db: Session, document_id: uuid.UUID, error_message: str) -> Document:
    db.rollback()
    document = get_document(db, document_id)
    chunk_repository.replace_chunks(db, document_id, [])
    _set_status(db, document, DocumentStatus.FAILED, error_message)
    return document


def _set_status(
    db: Session,
    document: Document,
    status: DocumentStatus,
    error_message: str | None = None,
) -> None:
    document.status = status
    document.error_message = error_message
    db.commit()
