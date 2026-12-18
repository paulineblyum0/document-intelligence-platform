from itertools import pairwise

import pytest

from app.ingestion.chunking import chunk_pages, split_text
from app.ingestion.pdf import PageText


def test_short_text_is_a_single_chunk():
    assert split_text("A short paragraph.", chunk_size=100, overlap=10) == ["A short paragraph."]


def test_empty_text_gives_no_chunks():
    assert split_text("", chunk_size=100, overlap=10) == []


def test_chunks_never_exceed_chunk_size():
    text = " ".join(f"word{i}" for i in range(500))

    chunks = split_text(text, chunk_size=100, overlap=20)

    assert len(chunks) > 1
    assert all(len(chunk) <= 100 for chunk in chunks)


def test_consecutive_chunks_overlap():
    text = " ".join(f"word{i}" for i in range(300))

    chunks = split_text(text, chunk_size=100, overlap=30)

    for previous, current in pairwise(chunks):
        first_word = current.split()[0]
        assert first_word in previous


def test_prefers_paragraph_breaks():
    text = "A" * 60 + "\n\n" + "B" * 60

    chunks = split_text(text, chunk_size=100, overlap=10)

    assert chunks[0] == "A" * 60


def test_splits_text_without_any_spaces():
    chunks = split_text("x" * 250, chunk_size=100, overlap=20)

    assert len(chunks) == 3
    assert all(len(chunk) <= 100 for chunk in chunks)


@pytest.mark.parametrize("overlap", [-1, 50, 80])
def test_rejects_invalid_overlap(overlap):
    with pytest.raises(ValueError):
        split_text("some text", chunk_size=100, overlap=overlap)


def test_chunk_pages_numbers_chunks_across_pages_and_keeps_page_numbers():
    pages = [
        PageText(page_number=1, text="First page text."),
        PageText(page_number=2, text=""),
        PageText(page_number=3, text="Third page text."),
    ]

    chunks = chunk_pages(pages, chunk_size=100, overlap=10)

    assert [chunk.chunk_index for chunk in chunks] == [0, 1]
    assert [chunk.page_number for chunk in chunks] == [1, 3]
