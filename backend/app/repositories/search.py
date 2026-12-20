import uuid

from sqlalchemy import Row, func, select
from sqlalchemy.orm import Session

from app.db.models import Document, DocumentChunk


def keyword_search(
    db: Session,
    query_text: str,
    limit: int,
    document_id: uuid.UUID | None = None,
) -> list[Row]:
    query = func.websearch_to_tsquery("english", query_text)
    score = func.ts_rank_cd(DocumentChunk.search_vector, query).label("score")

    statement = (
        select(DocumentChunk, Document.filename, score)
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(DocumentChunk.search_vector.bool_op("@@")(query))
        .order_by(score.desc(), DocumentChunk.id)
        .limit(limit)
    )
    if document_id is not None:
        statement = statement.where(DocumentChunk.document_id == document_id)

    return list(db.execute(statement))
