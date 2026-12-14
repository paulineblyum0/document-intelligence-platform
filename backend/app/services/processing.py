import logging
import uuid

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Document, DocumentStatus
from app.ingestion.chunking import chunk_pages
from app.ingestion.pdf import PdfExtractionError, extract_pages
from app.repositories import chunk as chunk_repository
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
        db.rollback()
        _set_status(db, document, DocumentStatus.FAILED, str(exc))
    except FileNotFoundError:
        db.rollback()
        _set_status(db, document, DocumentStatus.FAILED, "The original file is missing")
    except Exception:
        db.rollback()
        logger.exception("Unexpected error while processing document %s", document_id)
        _set_status(
            db, document, DocumentStatus.FAILED, "Unexpected error while processing the document"
        )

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