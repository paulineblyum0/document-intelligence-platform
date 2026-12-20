import uuid

from sqlalchemy.orm import Session

from app.repositories import search as search_repository
from app.schemas.search import SearchResult


def keyword_search(
    db: Session,
    query_text: str,
    limit: int = 10,
    document_id: uuid.UUID | None = None,
) -> list[SearchResult]:
    rows = search_repository.keyword_search(db, query_text, limit, document_id)
    return [
        SearchResult(
            chunk_id=chunk.id,
            document_id=chunk.document_id,
            filename=filename,
            page_number=chunk.page_number,
            chunk_index=chunk.chunk_index,
            content=chunk.content,
            score=score,
        )
        for chunk, filename, score in rows
    ]
