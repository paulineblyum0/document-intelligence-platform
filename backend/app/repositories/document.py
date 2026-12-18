import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Document, DocumentStatus
from app.schemas.document import DocumentCreate, DocumentUpdate


def create_document(db: Session, data: DocumentCreate) -> Document:
    document = Document(**data.model_dump())
    db.add(document)
    db.flush()
    db.refresh(document)
    return document


def get_document(db: Session, document_id: uuid.UUID) -> Document | None:
    return db.get(Document, document_id)


def list_documents(db: Session, limit: int = 50, offset: int = 0) -> list[Document]:
    statement = (
        select(Document)
        .order_by(Document.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(statement))

def list_ids_by_status(db: Session, status: DocumentStatus) -> list[uuid.UUID]:
    return list(db.scalars(select(Document.id).where(Document.status == status)))


def update_document(db: Session, document: Document, data: DocumentUpdate) -> Document:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(document, field, value)
    db.flush()
    db.refresh(document)
    return document


def delete_document(db: Session, document: Document) -> None:
    db.delete(document)
    db.flush()