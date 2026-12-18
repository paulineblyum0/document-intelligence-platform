# Document Intelligence Platform

[![CI](https://github.com/paulineblyum0/document-intelligence-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/paulineblyum0/document-intelligence-platform/actions/workflows/ci.yml)

An application for uploading PDF documents, searching them and asking questions about them, with answers that cite their sources. Retrieval and answer quality are measured against a benchmark.

## Status

Built step by step as a learning project.

| Area | Status |
|---|---|
| PDF upload, validation and storage | Done |
| Text extraction with page numbers, cleaning and chunking | Done |
| Processing status and failure handling | Done |
| Document management UI | Done |
| CI (lint, formatting, migrations, tests, frontend build) | Done |
| Keyword search (PostgreSQL full-text search) | Next |
| Semantic and hybrid search (embeddings, pgvector) | Planned |
| Question answering with citations (RAG) | Planned |
| Retrieval and answer evaluation | Planned |
| Deployment | Planned |

## How it works

1. A PDF is uploaded and checked (PDF signature, 20 MB maximum).
2. The file is saved and a `documents` row records its metadata and status.
3. Text is extracted page by page, cleaned, and split into overlapping chunks of about 1,000 characters. Each chunk keeps its page number for citations.
4. Chunks are stored in `document_chunks`. If processing fails, the document is marked `failed` with a reason and keeps no chunks.

## Tech stack

- **Backend:** FastAPI, Pydantic, SQLAlchemy 2, Alembic, pypdf
- **Database:** PostgreSQL 17 (Docker)
- **Frontend:** React, TypeScript, Vite
- **Quality:** pytest, Ruff, ESLint, GitHub Actions

## Running locally

Requirements: Docker, Python 3.11 and Node.js 24.

**1. Start the database**

```bash
cp .env.example .env    # then set your own POSTGRES_PASSWORD
docker compose up -d
```

PostgreSQL is served on port 5433, so it doesn't conflict with a local install on 5432.

**2. Start the backend**

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000, with interactive docs at http://127.0.0.1:8000/docs.

**3. Start the frontend**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Running the tests

The tests use a separate database, so they never touch your development data. Create it once:

```bash
docker compose exec db createdb -U docintel document_intelligence_test
```

Then, from `backend`:

```bash
python -m pytest
ruff check .
ruff format --check .
```

The test setup refuses to run against any database whose name doesn't end in `_test`.

## Project structure

```
backend/
  app/
    api/            HTTP routes
    services/       business logic and transactions
    repositories/   database queries
    ingestion/      PDF extraction and chunking
    db/             ORM models and sessions
    schemas/        request and response models
    storage/        file storage
  migrations/       Alembic schema migrations
  tests/
frontend/
  src/              React app
```

## Limitations

- No authentication. Run it locally only, and don't upload sensitive documents to a shared deployment.
- Scanned PDFs are rejected, because there's no OCR yet.
- Processing runs during the upload request, so large PDFs make the upload slow.