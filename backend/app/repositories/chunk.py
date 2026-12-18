import uuid

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.models import DocumentChunk
from app.ingestion.chunking import ChunkData


def replace_chunks(db: Session, document_id: uuid.UUID, chunks: list[ChunkData]) -> None:
    db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document_id))
    db.add_all(
        [
            DocumentChunk(
                document_id=document_id,
                chunk_index=chunk.chunk_index,
                page_number=chunk.page_number,
                content=chunk.content,
            )
            for chunk in chunks
        ]
    )
    db.flush()


def list_chunks(db: Session, document_id: uuid.UUID) -> list[DocumentChunk]:
    statement = (
        select(DocumentChunk)
        .where(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.chunk_index)
    )
    return list(db.scalars(statement))
