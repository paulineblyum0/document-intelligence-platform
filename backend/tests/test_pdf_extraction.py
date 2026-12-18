import pytest

from app.ingestion.pdf import (
    NoExtractableTextError,
    PdfExtractionError,
    clean_text,
    extract_pages,
)

# --- extract_pages ---


def test_extracts_text_from_each_page_with_page_numbers(make_pdf):
    data = make_pdf(["Introduction to retrieval", "Results and discussion"])

    pages = extract_pages(data)

    assert [page.page_number for page in pages] == [1, 2]
    assert "Introduction to retrieval" in pages[0].text
    assert "Results and discussion" in pages[1].text


def test_keeps_blank_pages_so_numbering_stays_correct(make_pdf):
    data = make_pdf(["First page", "", "Third page"])

    pages = extract_pages(data)

    assert len(pages) == 3
    assert pages[1].text == ""
    assert pages[2].page_number == 3
    assert "Third page" in pages[2].text


def test_rejects_pdf_with_no_text(make_pdf):
    data = make_pdf(["", ""])

    with pytest.raises(NoExtractableTextError):
        extract_pages(data)


def test_rejects_corrupt_pdf():
    data = b"%PDF-1.4\nthis is not really a pdf\n"

    with pytest.raises(PdfExtractionError):
        extract_pages(data)


def test_rejects_truncated_pdf(make_pdf):
    data = make_pdf(["Some text"])[:100]

    with pytest.raises(PdfExtractionError):
        extract_pages(data)


# --- clean_text ---


def test_clean_text_removes_nul_characters():
    assert clean_text("abc\x00def") == "abcdef"


def test_clean_text_collapses_spaces_and_tabs():
    assert clean_text("too    many\t\tspaces") == "too many spaces"


def test_clean_text_limits_blank_lines():
    assert clean_text("para one\n\n\n\n\npara two") == "para one\n\npara two"


def test_clean_text_trims_spaces_around_line_breaks():
    assert clean_text("end of line   \n   start of next") == "end of line start of next"


def test_clean_text_strips_outer_whitespace():
    assert clean_text("  \n text \n  ") == "text"


def test_clean_text_joins_words_hyphenated_across_lines():
    assert clean_text("rein-\nforcement learning") == "reinforcement learning"


def test_clean_text_joins_wrapped_lines_but_keeps_paragraphs():
    text = "first line\nsecond line\n\nnew paragraph"

    assert clean_text(text) == "first line second line\n\nnew paragraph"
