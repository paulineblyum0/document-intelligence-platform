import re
from dataclasses import dataclass
from io import BytesIO

from pypdf import PdfReader


@dataclass(frozen=True)
class PageText:
    page_number: int
    text: str


class PdfExtractionError(Exception):
    pass


class NoExtractableTextError(PdfExtractionError):
    pass


def clean_text(text: str) -> str:
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pages(data: bytes) -> list[PageText]:
    try:
        reader = PdfReader(BytesIO(data))
        encrypted = reader.is_encrypted
        raw_pages = [] if encrypted else [page.extract_text() or "" for page in reader.pages]
    except Exception as exc:
        raise PdfExtractionError("The file could not be read as a PDF") from exc

    if encrypted:
        raise PdfExtractionError("Password-protected PDFs are not supported")

    pages = [
        PageText(page_number=number, text=clean_text(raw))
        for number, raw in enumerate(raw_pages, start=1)
    ]

    if not any(page.text for page in pages):
        raise NoExtractableTextError(
            "No extractable text found; scanned PDFs are not supported yet"
        )

    return pages
