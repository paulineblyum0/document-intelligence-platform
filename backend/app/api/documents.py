import uuid

from fastapi import APIRouter, Depends, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.storage.local import LocalStorage, get_storage
from app.db.session import get_db
from app.schemas.document import DocumentCreate, DocumentRead, DocumentUpdate
from app.services import document as document_service

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
def create_document(data: DocumentCreate, db: Session = Depends(get_db)):
    return document_service.create_document(db, data)


@router.get("", response_model=list[DocumentRead])
def list_documents(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    return document_service.list_documents(db, limit=limit, offset=offset)


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(document_id: uuid.UUID, db: Session = Depends(get_db)):
    return document_service.get_document(db, document_id)

@router.post("/upload", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
def upload_document(
    file: UploadFile,
    db: Session = Depends(get_db),
    storage: LocalStorage = Depends(get_storage),
):
    data = file.file.read(settings.max_upload_bytes + 1)
    return document_service.upload_document(db, storage, file.filename, data)

@router.patch("/{document_id}", response_model=DocumentRead)
def update_document(
    document_id: uuid.UUID,
    data: DocumentUpdate,
    db: Session = Depends(get_db),
):
    return document_service.update_document(db, document_id, data)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
    storage: LocalStorage = Depends(get_storage),
) -> None:
    document_service.delete_document(db, storage, document_id)