import os

os.environ["POSTGRES_DB"] = "document_intelligence_test"

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from fpdf import FPDF
from sqlalchemy import text

from app.core.config import settings
from app.db.session import SessionLocal, engine
from app.main import app
from app.storage.local import LocalStorage, get_storage

BACKEND_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session", autouse=True)
def test_database():
    if not settings.postgres_db.endswith("_test"):
        pytest.exit(f"Refusing to run tests against database {settings.postgres_db!r}")
    command.upgrade(Config(str(BACKEND_DIR / "alembic.ini")), "head")
    yield


@pytest.fixture(autouse=True)
def clean_tables():
    yield
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE TABLE document_chunks, documents"))


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def storage(tmp_path):
    test_storage = LocalStorage(tmp_path / "uploads")
    app.dependency_overrides[get_storage] = lambda: test_storage
    yield test_storage
    app.dependency_overrides.clear()


@pytest.fixture
def make_pdf():
    def _make_pdf(pages: list[str]) -> bytes:
        pdf = FPDF()
        pdf.set_font("Helvetica", size=12)
        for page_text in pages:
            pdf.add_page()
            if page_text:
                pdf.multi_cell(0, 10, page_text)
        return bytes(pdf.output())

    return _make_pdf


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
