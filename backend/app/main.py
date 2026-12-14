from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import documents, health
from app.services.document import DocumentNotFoundError

app = FastAPI(
    title="Document Intelligence Platform",
    version="0.1.0",
)

app.include_router(health.router)
app.include_router(documents.router)


@app.exception_handler(DocumentNotFoundError)
async def document_not_found_handler(request: Request, exc: DocumentNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})