from dataclasses import dataclass

from app.ingestion.pdf import PageText

SEPARATORS = ("\n\n", "\n", ". ", " ")


@dataclass(frozen=True)
class ChunkData:
    chunk_index: int
    page_number: int
    content: str


def split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if not 0 <= overlap < chunk_size // 2:
        raise ValueError("overlap must be at least 0 and less than half of chunk_size")

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            end = _find_break(text, start, end)

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        next_start = end - overlap
        space = text.find(" ", next_start, end)
        start = space + 1 if space != -1 else next_start

    return chunks


def _find_break(text: str, start: int, end: int) -> int:
    search_from = start + (end - start) // 2
    for separator in SEPARATORS:
        position = text.rfind(separator, search_from, end)
        if position != -1:
            return position + len(separator)
    return end


def chunk_pages(pages: list[PageText], chunk_size: int, overlap: int) -> list[ChunkData]:
    chunks = []
    for page in pages:
        for content in split_text(page.text, chunk_size, overlap):
            chunks.append(
                ChunkData(
                    chunk_index=len(chunks),
                    page_number=page.page_number,
                    content=content,
                )
            )
    return chunks
